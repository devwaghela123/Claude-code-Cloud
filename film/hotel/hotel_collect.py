"""Collect each shot's chunk clips from the batch folders into one folder for the cut (newest batch wins per shot).
  python film/hotel/hotel_collect.py render/hotel_film/final render/hotel_film/fA render/hotel_film/fB render/hotel_film/pB ...
"""
import os
import shutil
import sys

out, batches = sys.argv[1], sys.argv[2:]
os.makedirs(out, exist_ok=True)
for b in batches:
    if not os.path.isdir(b):
        continue
    for shot in sorted(os.listdir(b)):
        src = os.path.join(b, shot)
        if not os.path.isdir(src) or not any(f.endswith(".mp4") for f in os.listdir(src)):
            continue
        dst = os.path.join(out, shot)
        shutil.rmtree(dst, ignore_errors=True)
        os.makedirs(dst)
        for f in os.listdir(src):
            if f.endswith((".mp4", ".json")):
                os.symlink(os.path.abspath(os.path.join(src, f)), os.path.join(dst, f))
        print(shot, "<-", b)
