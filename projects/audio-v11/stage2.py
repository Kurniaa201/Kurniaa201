import json, subprocess, numpy as np, os
SR=24000; B='/home/user/work/v11'; HOP=240
def load(p):
    pcm=subprocess.run(["ffmpeg","-v","error","-nostdin","-i",p,"-f","f32le","-ac","1","-ar",str(SR),"-"],capture_output=True,check=True).stdout
    return np.frombuffer(pcm,np.float32).copy()
def save(x,p):
    subprocess.run(["ffmpeg","-v","error","-nostdin","-y","-f","f32le","-ar",str(SR),"-ac","1","-i","-","-c:a","pcm_s16le",p],input=x.astype(np.float32).tobytes(),check=True)
def frames(x):
    n=len(x)//HOP; db=10*np.log10((x[:n*HOP].reshape(n,HOP)**2).mean(1)+1e-12)
    return db, db>np.percentile(db,95)-35
def pauses(act):
    idx=np.where(act)[0]; a,b=idx[0],idx[-1]; out=[]; i=a
    while i<=b:
        if not act[i]:
            j=i
            while j<=b and not act[j]: j+=1
            if (j-i)*HOP/SR>=0.25: out.append((i*HOP,j*HOP))
            i=j
        else: i+=1
    return a*HOP,(b+1)*HOP,out
xs={k:load(f'{B}/s1/{k:02d}.wav') for k in range(1,11)}
means={}
for k,x in xs.items():
    _,act=frames(x); a,b,ps=pauses(act); means[k]=np.mean([(e-s)/SR for s,e in ps])
TM=float(np.median(list(means.values()))); print('target pause mean',round(TM,3))
os.makedirs(f'{B}/s2',exist_ok=True); fade=int(0.01*SR)
for k,x in xs.items():
    _,act=frames(x); a,b,ps=pauses(act); f=TM/means[k]
    out=[]; cur=a
    for s,e in ps:
        L=e-s; NL=int(np.clip(L*f,0.25*SR,1.6*SR)) if L>=0.25*SR else L
        if L*f>1.6*SR and L>1.6*SR: NL=L if L<1.6*SR else int(1.6*SR)
        out.append(x[cur:s])
        seg=x[s:e]
        if NL<L:
            h=NL//2; p1=seg[:h].copy(); p2=seg[L-(NL-h):].copy()
            r=np.linspace(0,1,fade); p1[-fade:]=p1[-fade:]*(1-r)+p2[:fade]*r; p2=p2[fade:]
            out.append(np.concatenate([p1,p2]))
        elif NL>L:
            h=L//2; out.append(np.concatenate([seg[:h],np.zeros(NL-L,np.float32),seg[h:]]))
        else: out.append(seg)
        cur=e
    out.append(x[cur:b])
    y=np.concatenate(out)
    y=np.concatenate([np.zeros(int(0.05*SR),np.float32),y,np.zeros(int(0.1*SR),np.float32)])
    save(y,f'{B}/s2/{k:02d}.wav')
    print(k,'pause factor',round(f,3),'dur',round(len(x)/SR,1),'->',round(len(y)/SR,1))
