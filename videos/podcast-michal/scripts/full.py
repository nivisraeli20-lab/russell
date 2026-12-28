import os
for k in("OPENBLAS_NUM_THREADS","OMP_NUM_THREADS"):os.environ[k]="1"
from track import *
from multiprocessing import Pool
f0=sf.info("full.wav").frames;C=60*sr;V=1*sr
def go(i):
    a=max(0,i*C-V);f=sf.SoundFile("full.wav");f.seek(a);m=f.read(min(f0,(i+1)*C+V)-a)[:,0]
    return i,a,fix3(m) if len(m)>5*sr else m
if __name__=="__main__":
    n0=-(-f0//C);o=np.zeros(f0);W=np.zeros(f0)
    with Pool(4) as p:
        for i,a,y in p.imap_unordered(go,range(n0)):
            w=np.ones(len(y));r=np.linspace(0,1,2*V)
            if i>0:w[:2*V]=r[:len(w)]
            if i<n0-1:w[-2*V:]=np.minimum(w[-2*V:],r[::-1])
            o[a:a+len(y)]+=y*w;W[a:a+len(y)]+=w
    print("min/max weight",W.min(),W.max());o/=np.maximum(W,1e-6);sf.write("full_v2.wav",o,sr,subtype="PCM_24");print("done",abs(o).max())
