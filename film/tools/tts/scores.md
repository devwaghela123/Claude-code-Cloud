# TTS bake-off (3 test lines; Orpheus 2 seeds each = 6 clips, Chatterbox 1 seed = 3 clips)

Scored on Modal: UTMOS22-strong (16 kHz), Whisper medium.en WER (normalized, brand variants mapped), librosa pyin F0.

| candidate | UTMOS mean | UTMOS min | WER mean | wps (L2) | F0 std (st) | F0 median Hz | spectral centroid Hz | max pause s | brand heard as |
|---|---|---|---|---|---|---|---|---|---|
| cbox_e35c30 | 4.49 | 4.46 | 4.8% | 4.63 | 5.1 | 129 | 500 | 0.28 | Avatore |
| cbox_e45c35 | 4.40 | 4.20 | 0.0% | 4.36 | 6.0 | 140 | 566 | 0.32 | Avator |
| cbox_e50c40 | 4.45 | 4.39 | 4.8% | 4.84 | 4.5 | 130 | 539 | 0.36 | a |
| orph_tara | 4.27 | 3.95 | 0.0% | 3.37 | 4.2 | 186 | 466 | 1.06 | Avatar |
| orph_leah | 4.50 | 4.44 | 0.0% | 3.38 | 5.7 | 200 | 763 | 0.76 | Avator, Avatore |
| orph_jess | 4.40 | 4.04 | 0.0% | 4.05 | 3.9 | 181 | 415 | 0.40 | Avatar |
| orph_mia | 4.39 | 4.10 | 0.0% | 3.83 | 3.7 | 226 | 1316 | 0.42 | Avatar |
| orph_zoe | 4.47 | 4.41 | 0.7% | 3.15 | 3.4 | 196 | 406 | 0.62 | Avator, Avatore |

Brand: never spelled out (no letter runs in any transcript); Whisper hears the one-word coinage as Avator/Avatar/Avatore.
Chatterbox default voice: F0 median 119-160 Hz (low/male register, not the requested female narrator), fast pace (4.4-4.8 wps), brand misheard as 'a Veter' once -> excluded.
Higgs Audio v2: skipped (Orpheus already at UTMOS ~4.5, near the metric ceiling; Higgs needs its own repo stack + voice-prompt setup).

Winner: Orpheus 3B ft, voice **zoe** (temperature 0.6/0.5, top_p 0.8, rep 1.1). UTMOS 4.47 vs leah 4.50 (within noise), but zoe is the darkest/softest
timbre (centroid ~406 Hz vs leah ~763 Hz, mia ~1316 Hz), calmest pace (~3.1 wps), natural pitch movement (~3.4 st std), WER 0.7% (one 'heat'->'yeet' take, rejected by take selection).

## Final lines (Orpheus zoe; best of 4 takes, 20-44 takes for v01/v06/v11/v12 to fit slots; trimmed, -18 LUFS, 48 kHz)

| line | take | duration s | slot s | fits | UTMOS | WER | F0 std st | takes ok/total |
|---|---|---|---|---|---|---|---|---|
| m01 | m01_t4 | 5.38 | - | - | 4.52 | 0% | 3.5 | 4/4 |
| m02 | m02_t2 | 8.42 | - | - | 4.50 | 0% | 3.0 | 4/4 |
| m03 | m03_t3 | 5.75 | - | - | 4.51 | 0% | 2.8 | 4/4 |
| m04 | m04_t4 | 7.43 | - | - | 4.53 | 0% | 3.8 | 4/4 |
| m05 | m05_t3 | 5.05 | - | - | 4.48 | 0% | 4.1 | 4/4 |
| m06 | m06_t1 | 8.73 | - | - | 4.55 | 0% | 3.2 | 4/4 |
| m07 | m07_t2 | 3.84 | - | - | 4.50 | 0% | 3.6 | 4/4 |
| m08 | m08_t2 | 2.84 | - | - | 4.48 | 0% | 3.0 | 4/4 |
| m09 | m09_t1 | 3.09 | - | - | 4.53 | 0% | 3.4 | 4/4 |
| m10 | m10_t3 | 11.07 | - | - | 4.52 | 0% | 3.1 | 4/4 |
| m11 | m11_t4 | 6.08 | - | - | 4.53 | 0% | 3.0 | 4/4 |
| m12 | m12_t3 | 13.74 | - | - | 4.51 | 0% | 2.9 | 4/4 |
| m13 | m13_t1 | 12.67 | - | - | 4.50 | 0% | 2.5 | 4/4 |
| m14 | m14_t3 | 9.46 | - | - | 4.52 | 0% | 3.5 | 4/4 |
| m15 | m15_t2 | 5.68 | - | - | 4.51 | 0% | 2.9 | 4/4 |
| m16 | m16_t4 | 1.70 | - | - | 4.33 | 0% | 2.2 | 4/4 |
| m17 | m17_t4 | 13.37 | - | - | 4.51 | 0% | 3.1 | 4/4 |
| m18 | m18_t4 | 3.23 | - | - | 4.54 | 0% | 3.7 | 4/4 |
| v01 | v01_t25 | 6.64 | 6.9 | yes | 4.50 | 0% | 3.5 | 44/44 |
| v02 | v02_t4 | 10.55 | 11.8 | yes | 4.51 | 0% | 3.4 | 4/4 |
| v03 | v03_t4 | 2.48 | 4.4 | yes | 4.50 | 0% | 2.7 | 3/4 |
| v04 | v04_t3 | 3.34 | 5.6 | yes | 4.45 | 0% | 3.9 | 4/4 |
| v05 | v05_t1 | 3.93 | 7.8 | yes | 4.44 | 0% | 2.5 | 4/4 |
| v06 | v06_t3 | 6.75 | 7.3 | yes | 4.51 | 0% | 2.9 | 18/20 |
| v07 | v07_t1 | 7.67 | 11.5 | yes | 4.43 | 0% | 2.6 | 4/4 |
| v08 | v08_t3 | 10.68 | 11.4 | yes | 4.51 | 0% | 2.9 | 4/4 |
| v09 | v09_t3 | 6.51 | 8.2 | yes | 4.47 | 0% | 3.4 | 4/4 |
| v10 | v10_t3 | 4.60 | 5.6 | yes | 4.51 | 0% | 2.4 | 4/4 |
| v11 | v11_t14 | 11.66 | 12.1 | yes | 4.51 | 0% | 2.7 | 20/20 |
| v12 | v12_t37 | 4.58 | 5.2 | yes | 4.42 | 0% | 3.4 | 42/44 |
| v13 | v13_t4 | 4.84 | 8.5 | yes | 4.49 | 0% | 3.0 | 4/4 |
| v14 | v14_t4 | 3.23 | 5.5 | yes | 4.54 | 0% | 3.7 | 4/4 |
