import track,wide,numpy as np,soundfile as sf
sr=48000
track.LO,track.HI=int(.0092*sr),int(.0175*sr)
def ext(m):
    y=m
    for p in range(3): y,P,z,g=track.once(y,5.5); print("pass",p,"active %.0f%%"%(100*(z>5.5).mean()),flush=True)
    return y
for nm,a,b in(("hook",629.44,650.24),("start",199.2,300)):
    m=sf.read("full_v2.wav",start=round(a*sr),stop=round(b*sr))[0];y=ext(m);sf.write(f"x_{nm}.wav",y,sr,subtype="PCM_24")
    print(nm,"change dB %.1f"%(20*np.log10((y-m).std()/m.std())))
    for lab,s in(("before",m),("after",y)):
        wide.x0=s;r=wide.scan(0,len(s)/sr);v=[q for q in r if q[1]==9];print("  ",lab,"9-20ms windows z>5:",sum(q[3]>5 for q in v),"top",sorted([float(q[3]) for q in v])[-4:])
