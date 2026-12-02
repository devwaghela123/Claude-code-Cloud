# AVITOR for Hotels v4: master (2 Dec 2026)

The master is 4:41.5, 1920 × 1080 at native 60 fps, H.264, with AAC audio at −16 LUFS. It is 255.5 MB, so it is split into
three parts because of GitHub's 100 MB limit. To rebuild it:

    cat AVITOR_for_Hotels_v4_1080p60_MASTER.mp4.part00 AVITOR_for_Hotels_v4_1080p60_MASTER.mp4.part01 AVITOR_for_Hotels_v4_1080p60_MASTER.mp4.part02 > AVITOR_for_Hotels_v4_1080p60.mp4
    sha256sum AVITOR_for_Hotels_v4_1080p60.mp4   # 80de5771a90e6daa234899f51c94f74f2a8bc3d96a3cf0af0e349807626b03ab

There is also a web copy, `film/out/AVITOR_for_Hotels_v4_1080p60_web.mp4`, at about 2.6 Mbps.

The shot script, inspection and spend are in `docs/films/08_hotel_spa/V4_SHOT_SCRIPT.md`. The code is in `film/hotel/v3/`
(`cut_v4.py`, `vo_lines_v4.json`, `extras_v4.py` and `film_v3.py`).
