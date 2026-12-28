import join,numpy as np,soundfile as sf
sr=48000;h=sf.read("e_hook.wav")[0];s=sf.read("e_start.wav")[0]
r=join.get(299.2,3856.88);F=int(.4*sr);k=round((299.2-199.2)*sr);w=np.linspace(0,1,F)
ep=np.concatenate([s[:k],s[k:k+F]*(1-w)+r[:F]*w,r[F:]])
print("episode sec",len(ep)/sr,"expected 3657.68")
def fade(x,i,o):
    x=x.copy();a=int(i*sr);b=int(o*sr);x[:a]*=np.linspace(0,1,a);x[-b:]*=np.linspace(1,0,b);return x
sf.write("final_raw.wav",np.concatenate([fade(h,.015,.3),fade(ep,.015,.3)]),sr,subtype="PCM_24")
