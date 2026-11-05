"""Copy files between a local folder and a Modal volume (the CLI's directory semantics are easy to get wrong).

  python modal_vol.py get <volume> <remote_dir> <local_dir>      # every file in remote_dir → local_dir (missing ok)
  python modal_vol.py put <volume> <local_dir> <remote_dir>
  python modal_vol.py getlist <volume> <local_dir> <name> ...    # named files from the volume root, skipping ones present
"""
import os
import sys

import modal

op, vol = sys.argv[1], modal.Volume.from_name(sys.argv[2], create_if_missing=True)
if op == "get":
    rem, loc = sys.argv[3], sys.argv[4]
    os.makedirs(loc, exist_ok=True)
    try:
        es = vol.listdir(rem)
    except Exception as e:                       # noqa: BLE001
        print("nothing cached:", e)
        es = []
    for e in es:
        dst = os.path.join(loc, os.path.basename(e.path))
        if not os.path.exists(dst):
            with open(dst, "wb") as f:
                for chunk in vol.read_file(e.path):
                    f.write(chunk)
    print(f"got {len(es)} files from {rem}")
elif op == "put":
    loc, rem = sys.argv[3], sys.argv[4]
    with vol.batch_upload(force=True) as b:
        b.put_directory(loc, rem)
    print(f"stored {len(os.listdir(loc))} files in {rem}")
elif op == "getlist":
    loc, names = sys.argv[3], sys.argv[4:]
    os.makedirs(loc, exist_ok=True)
    n = 0
    for nm in names:
        dst = os.path.join(loc, nm)
        if os.path.exists(dst):
            continue
        try:
            with open(dst + ".part", "wb") as f:
                for chunk in vol.read_file("/" + nm):
                    f.write(chunk)
            os.replace(dst + ".part", dst)
            n += 1
        except Exception as e:                   # noqa: BLE001
            os.path.exists(dst + ".part") and os.remove(dst + ".part")
            print("missing", nm, type(e).__name__)
    print(f"fetched {n} files")
