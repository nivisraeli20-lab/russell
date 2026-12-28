import soundfile as sf,numpy as np
sr=48000;rd=lambda p:sf.read(p)[0]
h=rd("d_hook_0.wav");s=np.concatenate([rd("d_start_%d.wav"%k) for k in(0,20,60)])
for nm,y in(("hook",h),("start",s)):
    x=rd(f"x_{nm}.wav");print(nm,len(x)-len(y));
    if len(y)<len(x):y=np.concatenate([y,x[len(y):]])
    sf.write(f"e_{nm}.wav",y[:len(x)],sr,subtype="PCM_24")
sf.write("e_all.wav",np.concatenate([rd("e_hook.wav"),rd("e_start.wav")]),sr,subtype="PCM_24")
f=sf.SoundFile("full.wav");p=[]
for a,b in((629.44,650.24),(199.2,300)):
    f.seek(round(a*sr));p.append(f.read(round(b*sr)-round(a*sr))[:,0])
sf.write("o_all.wav",np.concatenate(p),sr,subtype="PCM_24")
