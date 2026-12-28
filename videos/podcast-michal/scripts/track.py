import numpy as np, soundfile as sf, sys
from scipy.signal import firwin2,lfilter
sr=48000;n=4096;N=2*n;hp=1024
fr=np.fft.rfftfreq(N,1/sr);w=np.hanning(n)
BANDS=[(300,1500),(1500,4000),(4000,10000)]
MASK=[(fr>=a)&(fr<b) for a,b in BANDS];ALL=(fr>=1000)&(fr<10000)
LO,HI=int(.0028*sr),int(.0095*sr);K=np.ones(33)/33
def feats(m):
    T=(len(m)-n)//hp+1;E=np.zeros(T);A=np.zeros((T,HI-LO));Bn=np.zeros((3,T,HI-LO),"float32")
    for t in range(T):
        s=m[t*hp:t*hp+n];E[t]=s.std()
        if E[t]<.004: continue
        lp=np.log(np.abs(np.fft.rfft(s*w,N))**2+1e-12);lp-=np.convolve(lp,np.ones(201)/201,"same");lp=np.clip(lp,-4,4)
        for b,M in enumerate([ALL]+MASK):
            c=np.fft.irfft(lp*M)*N/(2*M.sum());c=(c-np.convolve(c,K,"same"))[LO:HI]
            if b==0:A[t]=c
            else:Bn[b-1,t]=c
    return E,A,Bn
def smooth(X,L):
    k=np.hanning(L+2)[1:-1];k/=k.sum();return np.apply_along_axis(lambda v:np.convolve(v,k,"same"),0,X)
def track(A,L=35,pen=.35):
    S=smooth(A,L);S/=1.4826*np.median(abs(S))+1e-9;Q=S[::6];T,D=Q.shape;V=Q[0].copy();bp=np.zeros((T,D),int);J=25.
    for t in range(1,T):
        best=V.copy();arg=np.arange(D)
        for k in range(-4,5):
            if k==0: continue
            v=np.full(D,-1e9);v[max(0,k):D+min(0,k)]=V[max(0,-k):D-max(0,k)]-pen*abs(k)
            u=v>best;best[u]=v[u];arg[u]=(np.arange(D)-k)[u]
        j=V.argmax();u=V[j]-J*.4>best;best[u]=V[j]-J*.4;arg[u]=j
        V=best+Q[t];bp[t]=arg
    p=np.zeros(T,int);p[-1]=V.argmax()
    for t in range(T-1,0,-1):p[t-1]=bp[t][p[t]]
    P=np.repeat(p,6)[:len(A)];P=np.pad(P,(0,len(A)-len(P)),"edge");return P,S[np.arange(len(A)),P]
def once(m,z0=4.0):
    E,A,Bn=feats(m);P,z=track(A);T=len(P);idx=np.arange(T)
    k=np.hanning(37)[1:-1];act=(E>.004)*1.
    g=np.stack([np.convolve(B[idx,P]*act,k,"same")/np.maximum(np.convolve(act,k,"same"),1e-3) for B in Bn])
    conf=np.clip((z-z0)/3,0,1);g=np.clip(g,0,.7)*conf
    # synthesis: 170 ms Hann blocks
    H=4096;W=np.hanning(2*H+1)[:-1];out=np.zeros(len(m)+2*H);ctx=4800;pm=np.pad(m,(H,2*H))
    out=np.zeros(len(pm))
    for st in range(0,len(pm)-2*H+1,H):
        c=min(T-1,max(0,(st+H-H-n//2)//hp));G=g[:,c];a0=max(0,st-ctx);seg=pm[a0:st+2*H]
        if G.max()>.02:
            h=firwin2(97,[0,200,800,2500,6500,14000,24000],[0,G[0]*.7,G[0],G[1],G[2],0,0],fs=sr)
            d=P[c]+LO;a=np.zeros(d+49);a[0]=1;a[d-48:d+49]+=h;seg=lfilter([1],a,seg)
        out[st:st+2*H]+=seg[st-a0:]*W
    return out[H:H+len(m)],(P+LO)/sr*1000,z,g
def fix3(m,passes=3):
    y=m
    for p in range(passes): y,*r=once(y)
    return y
if __name__=="__main__":
    from fix import detect
    for a in sys.argv[1:]:
        m,_=sf.read(a+"_orig.wav");o,_=sf.read(a+"_fix.wav");S=lambda q:tuple(int(sum(z>k for *_,z,g in detect(q))) for k in(5,6,7.5,12))
        print(a,"orig",S(m),"old fix",S(o),flush=True);y=m
        for p in range(4):
            y,P,z,g=once(y);print(" pass",p+1,S(y),"tracked %.0f%%"%(100*(z>5).mean()),"g p50/p90",np.round(np.percentile(g[:,z>5],[50,90],axis=1),2).tolist(),flush=True)
            sf.write(f"{a}_t{p+1}.wav",y,sr,subtype="PCM_24")
