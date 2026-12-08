import json, subprocess, numpy as np, os, math
SR=24000; B='/home/user/work/v11'
def ff(*a): subprocess.run(["ffmpeg","-v","error","-nostdin","-y",*a],check=True)
raw=json.load(open(f'{B}/analyze-raw.json'))
T_art=float(np.median([r['artic'] for r in raw])); F0=float(np.median([r['f0'] for r in raw]))
os.makedirs(f'{B}/s1',exist_ok=True)
log=[]
for r in raw:
    k=r['k']; dev=r['artic']/T_art-1
    tempo=1.0 if abs(dev)<=0.03 else T_art/r['artic']
    st=12*math.log2(r['f0']/F0)
    shift=0.0 if abs(st)<=0.9 else -(st-0.5*np.sign(st))
    af=[]
    if tempo!=1.0: af.append(f'atempo={tempo:.4f}')
    if shift: af.append(f'rubberband=pitch={2**(shift/12):.4f}:formant=preserved:pitchq=quality')
    src=f'{B}/raw/{k:02d}.wav'; dst=f'{B}/s1/{k:02d}.wav'
    ff('-i',src,*(['-af',','.join(af)] if af else []),dst)
    log.append(dict(k=k,tempo=round(tempo,3),semitone=round(float(shift),2)))
    print(k,'tempo',round(tempo,3),'shift st',round(float(shift),2))
json.dump(log,open(f'{B}/process-log.json','w'))
