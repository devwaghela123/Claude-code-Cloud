"""Sound for the 10 s recap: room tone, a soft swell, a light tap as each card lands. python f02_recap_sound.py out.wav"""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "tools"))
import prod_sound as SND
ev = [{"t": 0.0, "t1": 10.0, "k": "room"}, {"t": 0.0, "t1": 10.0, "k": "hum"}, {"t": 0.1, "k": "swell"}, {"t": 0.15, "k": "whoosh"}] + [{"t": 0.8 + i * 0.5, "k": "tap", "pan": -0.3 if i < 6 else 0.3} for i in range(12)]
ev += [{"t": 0.8 + 11 * 0.5 + 0.4, "k": "chime"}, {"t": 7.0, "k": "swell"}]
SND.build(10.0, ev, [], sys.argv[1], pad=False)
