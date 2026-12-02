# AVITOR for Hotels v3: master (2 Dec 2026)

The master is 3:20.6, 1920 × 1080 at native 60 fps, H.264 (CRF 15–17), AAC at 192k, −16 LUFS, 188.7 MB. It is split into
two parts because of GitHub's 100 MB limit. To rebuild it:

    cat AVITOR_for_Hotels_v3_1080p60_MASTER.mp4.part00 AVITOR_for_Hotels_v3_1080p60_MASTER.mp4.part01 > AVITOR_for_Hotels_v3_1080p60.mp4
    sha256sum AVITOR_for_Hotels_v3_1080p60.mp4   # eecef952bb2c87e08238a0c758f7169db5c98cde1efe1bac366b8eaf2364b949

There is also a web copy, `film/out/AVITOR_for_Hotels_v3_1080p60_web.mp4` (88.6 MB, 3.5 Mbps).

The shot script, inspection and spend are in `docs/films/08_hotel_spa/V3_SHOT_SCRIPT.md`; the code is in `film/hotel/v3/`.
