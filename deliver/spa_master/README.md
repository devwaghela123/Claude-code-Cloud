# AVITOR for Spas: master (3 Dec 2026)

The master is 3:27.7, 1920 × 1080 at native 60 fps, H.264, with AAC audio at −16 LUFS (true peak −1.4 dBTP). It is
180.3 MB, so it is split into two parts because of GitHub's 100 MB limit. To rebuild it:

    cat AVITOR_for_Spas_1080p60_MASTER.mp4.part00 AVITOR_for_Spas_1080p60_MASTER.mp4.part01 > AVITOR_for_Spas_1080p60.mp4
    sha256sum AVITOR_for_Spas_1080p60.mp4   # 083f921740b7bfef773e97a95a1762fe0dd97129bf7bcb31eb113674a79d2509

There is also a web copy, `film/out/AVITOR_for_Spas_1080p60_web.mp4` (70.5 MB, about 2.6 Mbps, same 1080p60).

The shot script, inspection, test findings and spend are in `docs/films/09_spa/SHOT_SCRIPT.md`. The code is in
`film/hotel/spa/` (`film_spa.py` for the picture, `cut_spa.py` for the cut). Clips: `render/hotel_film/spa_f1`, `spa_f1b`.
