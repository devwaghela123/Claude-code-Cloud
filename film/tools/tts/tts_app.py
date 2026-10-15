"""Open-weight TTS bake-off + line generation on Modal (ephemeral, `modal run`).

  modal run tts_app.py::bake      --plan plan.json --outdir samples/
  modal run tts_app.py::score_dir --plan plan.json --indir samples/ --out scores.json

Cost guards: one container per function, short scaledown, hard timeouts, weights cached
in the `tts2-cache` volume.
"""
import io
import json
import os

import modal

app = modal.App("tts2")
cache = modal.Volume.from_name("tts2-cache", create_if_missing=True)
ENV = {"HF_HOME": "/vol/hf", "TORCH_HOME": "/vol/torch",
       "HF_HUB_ENABLE_HF_TRANSFER": "1"}

orpheus_img = (modal.Image.debian_slim(python_version="3.12")
               .pip_install("vllm==0.11.0", "transformers==4.57.1", "snac==1.2.1", "soundfile", "hf_transfer")
               .env(ENV))
cbox_img = (modal.Image.debian_slim(python_version="3.11")
            .apt_install("ffmpeg", "git")
            .pip_install("chatterbox-tts==0.1.7", "soundfile", "hf_transfer")
            .env(ENV))
score_img = (modal.Image.debian_slim(python_version="3.11")
             .apt_install("ffmpeg", "git")
             .pip_install("torch==2.6.0", "torchaudio==2.6.0", "openai-whisper==20250625", "librosa==0.11.0",
                          "soundfile", "jiwer", "numpy<2")
             .env(ENV))

COMMON = dict(volumes={"/vol": cache}, max_containers=1, scaledown_window=2)


def _wav_bytes(x, sr):
    import numpy as np
    import soundfile as sf
    x = np.asarray(x, dtype="float32").reshape(-1)
    buf = io.BytesIO()
    sf.write(buf, x, sr, subtype="PCM_16", format="WAV")
    return buf.getvalue()


@app.function(gpu="L40S", image=orpheus_img, timeout=1500, **COMMON)
def orpheus_gen(items: list) -> list:
    import time
    import numpy as np
    import torch
    from snac import SNAC
    from transformers import AutoTokenizer
    from vllm import LLM, SamplingParams
    t0 = time.time()
    repo = "unsloth/orpheus-3b-0.1-ft"     # ungated mirror of canopylabs/orpheus-3b-0.1-ft
    tok = AutoTokenizer.from_pretrained(repo)
    llm = LLM(model=repo, dtype="bfloat16", max_model_len=4096, gpu_memory_utilization=0.7)
    snac = SNAC.from_pretrained("hubertsiuzdak/snac_24khz").eval().to("cuda")
    cache.commit()
    print(f"load {time.time() - t0:.1f}s")
    prompts, params = [], []
    for it in items:
        ids = [128259] + tok(f"{it['voice']}: {it['text']}").input_ids + [128009, 128260, 128261, 128257]
        prompts.append({"prompt_token_ids": ids})
        params.append(SamplingParams(temperature=it.get("temperature", 0.6), top_p=it.get("top_p", 0.8),
                                     repetition_penalty=it.get("rep", 1.1), max_tokens=3600,
                                     stop_token_ids=[128258], seed=it.get("seed", 0)))
    t1 = time.time()
    outs = llm.generate(prompts, params)
    print(f"gen {len(items)} in {time.time() - t1:.1f}s")
    res = []
    for it, o in zip(items, outs):
        toks = list(o.outputs[0].token_ids)
        if 128257 in toks:
            toks = toks[len(toks) - toks[::-1].index(128257):]
        codes = [t - 128266 for t in toks if t >= 128266]
        codes = codes[: len(codes) // 7 * 7]
        l1, l2, l3 = [], [], []
        for i in range(len(codes) // 7):
            c = codes[7 * i: 7 * i + 7]
            c = [c[j] - j * 4096 for j in range(7)]
            if any(v < 0 or v >= 4096 for v in c):
                continue
            l1.append(c[0]); l2 += [c[1], c[4]]; l3 += [c[2], c[3], c[5], c[6]]
        if not l1:
            res.append((it["id"], b"")); continue
        with torch.inference_mode():
            cs = [torch.tensor(v, device="cuda").unsqueeze(0) for v in (l1, l2, l3)]
            audio = snac.decode(cs).squeeze().float().cpu().numpy()
        res.append((it["id"], _wav_bytes(audio, 24000)))
    return res


@app.function(gpu="A10G", image=cbox_img, timeout=1500, **COMMON)
def cbox_gen(items: list) -> list:
    import time
    import torch
    from chatterbox.tts import ChatterboxTTS
    t0 = time.time()
    model = ChatterboxTTS.from_pretrained(device="cuda")
    cache.commit()
    print(f"load {time.time() - t0:.1f}s")
    res = []
    for it in items:
        torch.manual_seed(it.get("seed", 0))
        t = time.time()
        wav = model.generate(it["text"], exaggeration=it.get("exag", 0.5), cfg_weight=it.get("cfg", 0.5),
                             temperature=it.get("temperature", 0.8))
        print(it["id"], f"{time.time() - t:.1f}s")
        res.append((it["id"], _wav_bytes(wav.squeeze().cpu().numpy(), model.sr)))
    return res


def _pitch(path):
    import numpy as np
    import librosa
    y, sr = librosa.load(path, sr=16000)
    f0, vf, _ = librosa.pyin(y, fmin=70, fmax=500, sr=sr, frame_length=1024, hop_length=160)
    f0 = f0[vf & ~np.isnan(f0)]
    if len(f0) < 10:
        return 0.0, 0.0
    st = 12 * np.log2(f0 / np.median(f0))
    return float(np.std(st)), float(np.median(f0))


@app.function(gpu="L4", image=score_img, timeout=1800, cpu=8, **COMMON)
def score(items: list) -> list:
    """items: (id, wav bytes, text). Returns metrics per clip."""
    import re
    import tempfile
    import time
    from multiprocessing import Pool
    import numpy as np
    import librosa
    import soundfile as sf
    import torch
    import whisper
    import jiwer
    from difflib import SequenceMatcher
    from whisper.normalizers import EnglishTextNormalizer
    t0 = time.time()
    norm = EnglishTextNormalizer()
    asr = whisper.load_model("medium.en", download_root="/vol/whisper", device="cuda")
    utmos = torch.hub.load("tarepan/SpeechMOS:v1.2.0", "utmos22_strong", trust_repo=True).cuda().eval()
    cache.commit()
    print(f"load {time.time() - t0:.1f}s")
    tmp = tempfile.mkdtemp()
    paths = []
    for i, (cid, b, text) in enumerate(items):
        p = f"{tmp}/{i}.wav"
        open(p, "wb").write(b)
        paths.append(p)
    with Pool(8) as pool:
        pitches = pool.map(_pitch, paths)

    def brandmap(words):
        out = []
        for w in words:
            out.append("avitor" if SequenceMatcher(None, w, "avitor").ratio() >= 0.6 and len(w) >= 4 else w)
        return out

    res = []
    for (cid, b, text), p, (f0std, f0med) in zip(items, paths, pitches):
        y, sr = sf.read(p, dtype="float32")
        if y.ndim > 1:
            y = y.mean(1)
        dur = len(y) / sr
        y16 = librosa.resample(y, orig_sr=sr, target_sr=16000)
        # speech region / internal pauses from a 20 ms RMS envelope
        hop = 320
        rms = np.sqrt(np.convolve(y16 ** 2, np.ones(hop) / hop, mode="same")[::hop] + 1e-12)
        db = 20 * np.log10(rms + 1e-9)
        thr = max(db.max() - 40, -55)
        on = np.where(db > thr)[0]
        s0, s1 = (on[0], on[-1]) if len(on) else (0, len(db) - 1)
        speech = (s1 - s0 + 1) * 0.02
        gaps, run = [], 0
        for v in db[s0:s1 + 1] > thr:
            run = 0 if v else run + 1
            gaps.append(run)
        max_gap = max(gaps) * 0.02 if gaps else 0.0
        clip = int(np.sum(np.abs(y) > 0.985))
        with torch.inference_mode():
            mos = float(utmos(torch.from_numpy(y16).unsqueeze(0).cuda(), 16000).item())
        r = asr.transcribe(p, language="en", temperature=0.0, fp16=True)
        hyp = r["text"].strip()
        rn, hn = norm(text.replace("AVITOR", "Avitor")), norm(hyp)
        rw, hw = brandmap(rn.split()), brandmap(hn.split())
        wer = jiwer.wer(" ".join(rw), " ".join(hw)) if rw else 0.0
        spelled = bool(re.search(r"\b[a-z]\b[ .-]*\b[a-z]\b[ .-]*\b[a-z]\b", hyp.lower().replace("'", ""))) or "A-V" in hyp.upper()
        ends_ok = rw[-2:] == hw[-2:] if len(rw) >= 2 else True
        res.append(dict(id=cid, dur=round(dur, 2), speech=round(speech, 2), wps=round(len(text.split()) / max(speech, 0.1), 2),
                        utmos=round(mos, 3), wer=round(wer, 3), f0std=round(f0std, 2), f0med=round(f0med, 1),
                        max_gap=round(max_gap, 2), clip=clip, ends_ok=ends_ok, spelled=spelled, hyp=hyp))
        print(cid, res[-1]["utmos"], res[-1]["wer"], hyp)
    return res


def _save(pairs, outdir):
    os.makedirs(outdir, exist_ok=True)
    for cid, b in pairs:
        if b:
            open(os.path.join(outdir, f"{cid}.wav"), "wb").write(b)


@app.local_entrypoint()
def bake(plan: str, outdir: str, scores: str = ""):
    """plan.json: list of items with engine ('orpheus'|'cbox'), id, text, params."""
    items = json.load(open(plan))
    texts = {it["id"]: it["text"] for it in items}
    allpairs = []
    for engine, fn in (("cbox", cbox_gen), ("orpheus", orpheus_gen)):
        sub = [it for it in items if it["engine"] == engine]
        if sub:
            pairs = fn.remote(sub)
            _save(pairs, outdir)
            allpairs += pairs
            print(engine, "done", len(pairs))
    if scores:
        res = score.remote([(cid, b, texts[cid]) for cid, b in allpairs if b])
        json.dump(res, open(scores, "w"), indent=1)


@app.local_entrypoint()
def score_dir(plan: str, indir: str, out: str):
    items = json.load(open(plan))
    batch = []
    for it in items:
        p = os.path.join(indir, f"{it['id']}.wav")
        if os.path.exists(p):
            batch.append((it["id"], open(p, "rb").read(), it["text"]))
    json.dump(score.remote(batch), open(out, "w"), indent=1)
