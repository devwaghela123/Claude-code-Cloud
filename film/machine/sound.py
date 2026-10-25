"""Sound design for the 30 s machine film, generated (nothing licensed):
lab room tone + slow pad, light switches, fan spin-up and airflow, compressor hum, section whooshes,
the expansion-valve hiss, the air-side surge and a closing swell.   python sound.py <out.wav>"""
import subprocess, sys
out = sys.argv[1]; T = 30.0
fps = 30
parts, labels = [], []
def add(expr, name):
    parts.append(expr + f"[{name}]"); labels.append(f"[{name}]")
def at(t): return int(t * 1000)
# room tone + a quiet, slowly opening pad (A minor 9, filtered)
add(f"anoisesrc=color=brown:duration={T}:amplitude=0.5:seed=4,lowpass=f=500,volume=0.02,aformat=channel_layouts=stereo", "room")
add(f"sine=f=110:d={T}[p1];sine=f=164.8:d={T}[p2];sine=f=246.9:d={T}[p3];sine=f=329.6:d={T}[p4];"
    f"[p1][p2][p3][p4]amix=inputs=4:normalize=1,tremolo=f=0.15:d=0.3,lowpass=f=1400,afade=t=in:d=6,afade=t=out:st={T-3}:d=3,volume=0.10,aformat=channel_layouts=stereo", "pad")
# seven light slots clicking on (frames 14..38)
for i in range(7):
    t = (14 + i * 4) / fps
    add(f"anoisesrc=color=white:duration=0.05:amplitude=0.6:seed={10+i},highpass=f=1800,afade=t=out:d=0.05,volume=0.25,aformat=channel_layouts=stereo,adelay={at(t)}|{at(t)}", f"cl{i}")
# fan: spin-up (1.0-3.0 s), cruise, surge for the air-side branch (23-26 s)
add(f"anoisesrc=color=pink:duration={T}:amplitude=0.6:seed=7,bandpass=f=700:w=900,volume='if(lt(t,1),0,if(lt(t,3),0.10*(t-1)/2,if(lt(t,23),0.10,if(lt(t,24),0.10+0.08*(t-23),if(lt(t,26.3),0.18,max(0.1,0.18-0.04*(t-26.3)))))))':eval=frame,aformat=channel_layouts=stereo", "fan")
# compressor hum from 4.3 s (50 Hz family + a little mechanical noise)
add(f"sine=f=50:d={T}[h1];sine=f=100:d={T}[h2];sine=f=150:d={T}[h3];anoisesrc=color=brown:duration={T}:amplitude=0.4:seed=9,lowpass=f=260[h4];"
    f"[h1][h2][h3][h4]amix=inputs=4:normalize=1,volume='if(lt(t,4.3),0,min(1,(t-4.3)/0.8))*0.22':eval=frame,aformat=channel_layouts=stereo", "hum")
# section whooshes
for i, f in enumerate([120, 270, 420, 540, 660, 780]):
    t = f / fps - 0.5
    add(f"anoisesrc=color=pink:duration=1.2:amplitude=0.6:seed={20+i},highpass=f=400,lowpass=f=5000,afade=t=in:d=0.6:curve=qsin,afade=t=out:st=0.6:d=0.6:curve=qsin,volume=0.12,aformat=channel_layouts=stereo,adelay={at(t)}|{at(t)+30}", f"wh{i}")
# expansion valve hiss (frame ~470) and a soft chime for each new step
add(f"anoisesrc=color=white:duration=1.4:amplitude=0.5:seed=31,highpass=f=3500,afade=t=in:d=0.08,afade=t=out:st=0.4:d=1.0,volume=0.16,aformat=channel_layouts=stereo,adelay={at(470/fps)}|{at(470/fps)}", "hiss")
for i, f in enumerate([150, 300, 450, 570, 690]):
    t = f / fps
    add(f"sine=f={[880, 988, 1175, 1319, 1047][i]}:d=1.2,afade=t=in:d=0.005,afade=t=out:st=0.05:d=1.1:curve=exp,volume=0.07,aformat=channel_layouts=stereo,adelay={at(t)}|{at(t)}", f"ch{i}")
# closing swell + low hit at the end title
add(f"sine=f=55:d=2.5,afade=t=in:d=0.02,afade=t=out:st=0.2:d=2.2:curve=exp,volume=0.3,aformat=channel_layouts=stereo,adelay={at(27.3)}|{at(27.3)}", "hit")
add(f"sine=f=220:d=3.5[s1];sine=f=329.6:d=3.5[s2];sine=f=440:d=3.5[s3];[s1][s2][s3]amix=inputs=3:normalize=1,afade=t=in:d=1.4:curve=qsin,afade=t=out:st=1.6:d=1.9,volume=0.16,aformat=channel_layouts=stereo,adelay={at(26.0)}|{at(26.0)}", "sw")
fl = ";".join(parts) + ";" + "".join(labels) + f"amix=inputs={len(labels)}:normalize=0,alimiter=limit=0.9,apad=whole_dur={T},atrim=0:{T},afade=t=out:st={T-1.0}:d=1.0[out]"
subprocess.run(["ffmpeg", "-v", "error", "-y", "-filter_complex", fl, "-map", "[out]", "-ar", "48000", "-c:a", "pcm_s16le", out], check=True)
print("->", out)
