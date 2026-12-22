import re, sys, numpy as np, soundfile as sf
from kokoro_onnx import Kokoro
d='/home/user/hyperframes/tiktok/ricksclips-free/tools/'
k=Kokoro(d+'kokoro-v1.0.onnx', d+'voices-v1.0.bin')
text=open(sys.argv[1]).read().strip()
voice=sys.argv[3] if len(sys.argv)>3 else 'am_michael'
speed=float(sys.argv[4]) if len(sys.argv)>4 else 1.15
parts=[]; sr=24000
for line in [x for x in re.split(r'(?<=[.?!])\s+', text.replace('\n',' ')) if x.strip()]:
    a,sr=k.create(line, voice=voice, speed=speed, lang='en-us')
    # trim edge silence, keep a short gap so there is no dead air
    nz=np.where(np.abs(a)>0.01)[0]; a=a[max(0,nz[0]-240):nz[-1]+480]
    parts += [a, np.zeros(int(sr*0.07),dtype=a.dtype)]
out=np.concatenate(parts); out=out/np.abs(out).max()*0.89
sf.write(sys.argv[2], out, sr); print(len(out)/sr)
