import os
for k in("OPENBLAS_NUM_THREADS","OMP_NUM_THREADS"):os.environ[k]="1"
import track,numpy as np,soundfile as sf
from multiprocessing import Pool
sr=48000;track.LO,track.HI=int(.0092*sr),int(.0175*sr);A=196*sr;B=int(3859*sr);C=60*sr;V=sr
def go(i):
    a=max(A,A+i*C-V);b=min(B,A+(i+1)*C+V);y=sf.read("full_v2.wav",start=a,stop=b)[0]
    for _ in range(3):y=track.once(y,5.5)[0]
    return i,a,y
if __name__=="__main__":
    n=-(-(B-A)//C);o=np.zeros(B);W=np.zeros(B)
    with Pool(4) as p:
        for i,a,y in p.imap_unordered(go,range(n)):
            w=np.ones(len(y));r=np.linspace(0,1,2*V)
            if i>0:w[:2*V]=r[:len(w)]
            if i<n-1:w[-2*V:]=np.minimum(w[-2*V:],r[::-1])
            o[a:a+len(y)]+=y*w;W[a:a+len(y)]+=w
    o[A:]/=np.maximum(W[A:],1e-6);sf.write("full_x.wav",o,sr,subtype="PCM_24");print("EXT DONE",W[A:].min(),flush=True)
