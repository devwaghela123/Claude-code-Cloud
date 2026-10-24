# Working rules for this repo (AVITOR / Jivo Smart Climtech)

## Rendering and compute
- **GPU rule:** if a render on Modal GPUs is estimated to cost **US$2.50 or less**, use GPUs (no need to ask).
  Above $2.50, ask first with the estimate and the cheaper CPU option.
- **Ask before slow renders:** if a render will take longer than ~15 minutes on the available hardware,
  ask first: wait, spend Modal credits, or use the friend's RTX 4060 PC.
- **Modal token expired → stop and ask** for a fresh token; do not silently fall back to slow local rendering.
- Modal credits are a monthly free allowance (billed above it). Keep a spend limit set; report spend after each job.
- Keynote (Remotion, headless Chrome WebGL): GPU path on Modal still needs a one-time test; CPU fan-out
  (`film/tools/modal_remotion.py`) is the proven fallback (~20 min, ~$2 per full video).
- Never commit or publish credentials (Modal token lives only in `~/.modal.toml`; ElevenLabs key via `XI_KEY` env).
