import numpy as np, soundfile as sf, sys
from scipy.signal import lfilter
sr=48000
def sharp(a): return a-np.convolve(a,np.ones(41)/41,"same")
n=8192; W=np.hanning(n); fr=np.fft.rfftfreq(2*n,1/sr); B=(fr<1000)|(fr>10000)
def ceps(m):
    acc=0;k=0
    for i in range(0,len(m)-n,n//4):
        s=m[i:i+n]
        if s.std()<0.006: continue
        lp=np.log(np.abs(np.fft.rfft(s*W,2*n))**2+1e-12); lp-=np.convolve(lp,np.ones(401)/401,"same"); lp[B]=0
        acc=acc+np.fft.irfft(lp);k+=1
    return (acc/k,k) if k>=6 else (None,k)
def detect(m,win=2.0,hop=.5,thr=6.5):
    L=int(win*sr);H=int(hop*sr);r=[]
    lo,hi=int(.0035*sr),int(.0085*sr); gain=2*n/ (2*(~B).sum())
    for i in range(0,len(m)-L,H):
        a,k=ceps(m[i:i+L])
        if a is None: r.append((i,0,0,0)); continue
        s=sharp(a); ref=1.4826*np.median(abs(s[int(.003*sr):int(.03*sr)])); c=s[lo:hi]; j=int(c.argmax())
        # log|1+g z^-d|^2 has cepstrum g at lag d; rescale for the band used
        r.append((i,j+lo,c[j]/ref,min(.85,c[j]*gain)))
    return r
if __name__=="__main__":
    t0,d=float(sys.argv[1]),float(sys.argv[2])
    f=sf.SoundFile("full.wav"); f.seek(int(t0*sr)); m=f.read(int(d*sr))[:,0]
    for i,dl,z,g in detect(m):
        if z>7: print("%d:%04.1f d=%.2fms z=%.1f g=%.2f"%(*divmod(t0+i/sr,60),dl/sr*1000,z,g))
