import sys, json, subprocess, numpy as np, re
SR=24000
def load(p):
    pcm=subprocess.run(["ffmpeg","-v","error","-nostdin","-i",p,"-f","f32le","-ac","1","-ar",str(SR),"-"],capture_output=True,check=True).stdout
    return np.frombuffer(pcm,np.float32).copy()
t=open('/home/user/Kurniaa201/naskah/video11-lebih-kuat-dari-yang-anda-kira.md').read().split('\n---\n',1)[1]
parts=re.split(r'^\[([^\]]+)\]\s*$',t,flags=re.M)
W=[len(parts[i+1].split()) for i in range(1,len(parts),2)]
res=[]
for k in range(1,11):
    x=load(f'/home/user/work/v11/{sys.argv[1]}/{k:02d}.wav')
    hop=240; n=len(x)//hop
    fr=x[:n*hop].reshape(n,hop)
    db=10*np.log10((fr**2).mean(1)+1e-12)
    ref=np.percentile(db,95); act=db>ref-35
    idx=np.where(act)[0]; a,b=idx[0],idx[-1]
    lead=a*hop/SR; trail=(n-b)*hop/SR
    seg=act[a:b+1]
    # pauses: runs of inactive >=0.25s
    runs=[];c=0
    for v in seg:
        if not v: c+=1
        else:
            if c*hop/SR>=0.25: runs.append(c*hop/SR)
            c=0
    runs=np.array(runs)
    span=(b-a+1)*hop/SR
    speech=span-runs.sum()
    # f0 by autocorr on loud frames
    f0=[]
    win=1024
    for i in range(a, b, 20):
        if db[i]<ref-15: continue
        s=x[i*hop:i*hop+win]
        if len(s)<win: break
        s=s-s.mean(); ac=np.correlate(s,s,'full')[win-1:]
        lo,hi=SR//300,SR//65
        j=lo+np.argmax(ac[lo:hi])
        if ac[j]>0.45*ac[0]: f0.append(SR/j)
    f0=np.array(f0)
    # spectrum: LTAS of active region
    y=x[a*hop:(b+1)*hop]
    N=2048; m=len(y)//N
    S=np.abs(np.fft.rfft(y[:m*N].reshape(m,N)*np.hanning(N),axis=1))**2
    e=(S).mean(0); fr_=np.fft.rfftfreq(N,1/SR)
    cent=(e*fr_).sum()/e.sum()
    bands=[80,160,320,640,1280,2560,5120,10000]
    bl=[10*np.log10(e[(fr_>=bands[i])&(fr_<bands[i+1])].sum()/e.sum()) for i in range(len(bands)-1)]
    r=dict(k=k,words=W[k-1],dur=len(x)/SR,lead=lead,trail=trail,span=span,
           wpm=W[k-1]/span*60,artic=W[k-1]/speech*60,pause_mean=runs.mean(),pause_long=(runs>1.5).sum(),pause_max=runs.max(),
           f0=np.median(f0),cent=cent,bands=[round(v,1) for v in bl])
    res.append(r)
    print(f"{k:02d} w={r['words']} dur={r['dur']:.1f} lead={lead:.2f} trail={trail:.2f} wpm={r['wpm']:.1f} artic={r['artic']:.1f} pause={r['pause_mean']:.2f}/{r['pause_max']:.2f} long={r['pause_long']} f0={r['f0']:.0f} cent={cent:.0f} bands={r['bands']}")
json.dump(res,open(f'/home/user/work/v11/analyze-{sys.argv[1]}.json','w'),default=float)
