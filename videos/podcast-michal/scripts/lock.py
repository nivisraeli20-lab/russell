from track import *
from scipy.ndimage import maximum_filter1d
FB=[(150,700),(700,1500),(1500,2800),(2800,5000),(5000,10000)]
FM=[(fr>=a)&(fr<b) for a,b in FB]
def gains(m,P,act,L=29):
    T=len(P);C=np.zeros((5,T))
    for t in range(T):
        if not act[t]: continue
        lp=np.log(np.abs(np.fft.rfft(m[t*hp:t*hp+n]*w,N))**2+1e-12);lp-=np.convolve(lp,np.ones(201)/201,"same");lp=np.clip(lp,-4,4)
        d=P[t]+LO
        for b,M in enumerate(FM):
            C[b,t]=(lp[M]*np.cos(2*np.pi*fr[M]*d/sr)).sum()/M.sum()
    k=np.hanning(L+2)[1:-1];den=np.maximum(np.convolve(act*1.,k,"same"),1e-3)
    return np.stack([np.convolve(c,k,"same")/den for c in C])
def apply(m,P,G):
    H=2048;W=np.hanning(2*H+1)[:-1];ctx=4800;pm=np.pad(m,(H,2*H));out=np.zeros(len(pm));T=len(P)
    for st in range(0,len(pm)-2*H+1,H):
        c=min(T-1,max(0,(st-n//2)//hp+0));c=min(T-1,max(0,int(round((st+H-H-n/2)/hp))));g=G[:,c];a0=max(0,st-ctx);seg=pm[a0:st+2*H]
        if abs(g).max()>.02:
            h=firwin2(129,[0,90,300,1100,2100,3800,7000,13000,24000],[0,0,g[0],g[1],g[2],g[3],g[4],0,0],fs=sr)
            d=P[c]+LO;a=np.zeros(d+65);a[0]=1;a[d-64:d+65]+=h;seg=lfilter([1],a,seg)
        out[st:st+2*H]+=seg[st-a0:]*W
    return out[H:H+len(m)]
def lockfix(m,rounds=1,iters=3,z1=6.0):
    y=m;info=[]
    for r in range(rounds):
        E,A,_=feats(y);P,z=track(A,L=29);act=E>.004
        lock=maximum_filter1d((z>z1)*1.,13);lock=np.convolve(lock,np.hanning(13)[1:-1]/np.hanning(13)[1:-1].sum(),"same")
        G=np.zeros((5,len(P)));base=y;g0=None
        for i in range(iters):
            g=gains(y,P,act);g0=g if g0 is None else g0
            G=np.clip(G+g*lock,0,.8);G[0]=np.minimum(G[0],1.05*G[1]);y=apply(base,P,G)
        g1=gains(y,P,act);L=lock>.5
        info.append((round(L.mean(),2),g0[:,L].mean(1).round(2).tolist(),g1[:,L].mean(1).round(2).tolist()))
    return y,info
if __name__=="__main__":
    from fix import detect
    S=lambda q:tuple(int(sum(z>k for *_,z,g in detect(q))) for k in(5,6,7.5,12))
    if sys.argv[1]=="synth":
        f=sf.SoundFile("full.wav");sdr=lambda r,y:round(10*np.log10((r**2).sum()/((r-y)**2).sum()),1)
        for t in(560,700):
            f.seek(t*sr);x=f.read(20*sr)[:,0];h=firwin2(97,[0,200,800,2500,6500,14000,24000],[0,.9,1.2,.8,.3,0,0],fs=sr);e=np.convolve(x,h)[48:48+len(x)];i=np.arange(len(x));d=(5.6+.6*np.sin(2*np.pi*i/sr/9))/1000*sr
            b=x+.5*np.interp(i-d,i,e);print("synth",t,"bleed",sdr(x,b),"v2",sdr(x,fix3(b)),"lock z5/z6/z7",[sdr(x,lockfix(b,z1=q)[0]) for q in(5,6,7)],"clean",[sdr(x,lockfix(x,z1=q)[0]) for q in(5,6,7)],flush=True)
    else:
        a=sys.argv[1];m=sf.read(a+"_orig.wav")[0];v2=sf.read(a+"_t3.wav")[0]
        E,A,_=feats(m);P,z=track(A,L=29);act=E>.004;L=z>5
        rep=lambda q:gains(q,P,act)[:,L].mean(1).round(2).tolist()
        y,info=lockfix(m);print(a,"orig",S(m),"v2",S(v2),"lock",S(y));print(a,"residual copy per band: orig",rep(m),"v2",rep(v2),"lock",rep(y),"\n",info)
        sf.write(a+"_lock.wav",y,sr,subtype="PCM_24")
