import json, subprocess, numpy as np, os, re
SR=24000; B='/home/user/work/v11'
def load(p):
    pcm=subprocess.run(["ffmpeg","-v","error","-nostdin","-i",p,"-f","f32le","-ac","1","-ar",str(SR),"-"],capture_output=True,check=True).stdout
    return np.frombuffer(pcm,np.float32).copy()
def ltas(x):
    N=4096; m=len(x)//N; F=x[:m*N].reshape(m,N)
    e=(F**2).mean(1); F=F[e>np.percentile(e,40)]
    S=(np.abs(np.fft.rfft(F*np.hanning(N),axis=1))**2).mean(0); f=np.fft.rfftfreq(N,1/SR)
    c=[63*2**(i/3) for i in range(0,31) if 63*2**(i/3)<11000]
    out=[]
    for fc in c:
        sel=(f>=fc/2**(1/6))&(f<fc*2**(1/6)); out.append(10*np.log10(S[sel].mean()+1e-20))
    out=np.array(out); return np.array(c), out-out.mean()
src=sys_src= 's2'
L={}
for k in range(1,11): c,L[k]=ltas(load(f'{B}/{src}/{k:02d}.wav'))
T=np.median(np.array(list(L.values())),0)
os.makedirs(f'{B}/s3',exist_ok=True)
rep={}
for k in range(1,11):
    g=T-L[k]; g=np.convolve(np.pad(g,1,mode='edge'),[0.25,0.5,0.25],'valid'); g=np.clip(g,-4,4)
    g[c<90]=np.clip(g[c<90],-2,2)
    ent=';'.join(f'entry({fc:.0f},{gv:.2f})' for fc,gv in zip(c,g))
    subprocess.run(["ffmpeg","-v","error","-nostdin","-y","-i",f'{B}/{src}/{k:02d}.wav',"-af",f"firequalizer=gain_entry='{ent}':delay=0.05:accuracy=5",f'{B}/s3/{k:02d}.wav'],check=True)
    rep[k]=float(np.abs(T-L[k]).mean())
    print(k,'mean |dev| dB before',round(rep[k],2),'max',round(float(np.abs(T-L[k]).max()),1))
L2={k:ltas(load(f'{B}/s3/{k:02d}.wav'))[1] for k in range(1,11)}
for k in range(1,11): print(k,'after',round(float(np.abs(T-L2[k]).mean()),2))
