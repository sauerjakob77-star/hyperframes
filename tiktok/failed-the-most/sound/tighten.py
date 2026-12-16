import sys, numpy as np, subprocess, re
src, out, tempo = sys.argv[1], sys.argv[2], float(sys.argv[3])
x = np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',src,'-f','f32le','-ac','1','-ar','44100','-'],capture_output=True).stdout, np.float32).copy()
sr = 44100
log = subprocess.run(['ffmpeg','-hide_banner','-i',src,'-af','silencedetect=n=-40dB:d=0.25','-f','null','-'],capture_output=True,text=True).stderr
st = [float(v) for v in re.findall(r'silence_start: ([\d.]+)', log)]
en = [float(v) for v in re.findall(r'silence_end: ([\d.]+)', log)]
LONG = {float(v) for v in sys.argv[4].split(",")} if len(sys.argv) > 4 else set()   # pauses before turns keep a little more air
segs, pos, mapping = [], 0, []
for s, e in zip(st, en):
    if s < 0.05: continue
    keep = 0.46 if any(abs(s - l) < 0.2 for l in LONG) else 0.34
    if e - s <= keep: continue
    cut = (e - s) - keep
    a, b = int((s + keep / 2) * sr), int((s + keep / 2 + cut) * sr)
    segs.append(x[pos:a]); pos = b; mapping.append((s, cut))
segs.append(x[pos:])
# short crossfades at each joint
outa = segs[0]
f = int(0.01 * sr); ramp = np.linspace(0, 1, f, dtype=np.float32)
for sg in segs[1:]:
    outa = np.concatenate([outa[:-f], outa[-f:] * (1 - ramp) + sg[:f] * ramp, sg[f:]])
subprocess.run(['ffmpeg','-v','error','-y','-f','f32le','-ar',str(sr),'-ac','1','-i','-','-af',f'atempo={tempo}','-c:a','libmp3lame','-b:a','192k',out], input=outa.tobytes(), check=True)
print('removed %.2fs, before %.2f, after tempo %.2f' % (sum(c for _, c in mapping), len(x) / sr, len(outa) / sr / tempo))
