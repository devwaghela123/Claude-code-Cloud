"""Sound for the 10 s recap: room tone, a soft swell, a light tap as each card lands. python f02_recap_sound.py out.wav"""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "tools"))
import prod_sound as SND
ev = [{"t": 0.0, "t1": 10.0, "k": "room"}, {"t": 0.1, "k": "swell"}] + [{"t": 0.9 + i * 0.85, "k": "tap", "pan": -0.3 if i < 4 else 0.3} for i in range(8)]
ev += [{"t": 0.9 + 7 * 0.85 + 0.4, "k": "chime"}]
SND.build(10.0, ev, [], sys.argv[1], pad=False)
