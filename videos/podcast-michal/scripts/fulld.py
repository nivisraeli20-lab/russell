import derev,os,time,numpy as np,soundfile as sf
sr=48000;A=196;B=3859;C=60;M=1.5;m=derev.load(4);t0=time.time()
R=list(range(A,B,C));PR=[616,676,796,856,1216,1276]
for k,a in enumerate(PR+[r for r in R if r not in PR]):
    f=f"dd/{a}.wav"
    if os.path.exists(f):continue
    b=min(B,a+C);s0=max(A,a-M);s1=min(B,b+M);x=sf.read("full_x.wav",start=int(s0*sr),stop=int(s1*sr))[0];g=.9/abs(x).max()
    y=derev.run(m,x*g,ov=.5)/g
    # keep 0.1 s extra each side for the crossfade
    e0=max(s0,a-.1);e1=min(s1,b+.1);y=y[int(round((e0-s0)*sr)):][:int(round((e1-e0)*sr))]
    sf.write("tmp.wav",y,sr,subtype="PCM_24");os.rename("tmp.wav",f);print(a,round(time.time()-t0),flush=True)
print("DEREV DONE",flush=True)
