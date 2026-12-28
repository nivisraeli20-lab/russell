import numpy as np,soundfile as sf,os
sr=48000;A,B,C=196,3859,60
def get(t0,t1):
    n0,n1=round(t0*sr),round(t1*sr);o=np.zeros(n1-n0);W=np.zeros(n1-n0);F=int(.2*sr)
    for a in range(A,B,C):
        b=min(B,a+C)
        if b+.1<t0 or a-.1>t1:continue
        y=sf.read(f"dd/{a}.wav")[0];w=np.ones(len(y));r=np.linspace(0,1,F)
        if a>A:w[:F]=r
        if b<B:w[-F:]=r[::-1]
        s=int(round((a-.1 if a>A else a)*sr))-n0;i0=max(0,-s);i1=min(len(y),n1-n0-s)
        if i1<=i0:continue
        o[s+i0:s+i1]+=y[i0:i1]*w[i0:i1];W[s+i0:s+i1]+=w[i0:i1]
    assert W.min()>.98,W.min();return o/W
