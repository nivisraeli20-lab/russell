import torch,yaml,numpy as np,soundfile as sf,time,sys
from audio_separator.separator.uvr_lib_v5.roformer.mel_band_roformer import MelBandRoformer
from scipy.signal import resample_poly
import inspect
def load(th):
    torch.set_num_threads(th)
    y=open("mdl/m.yaml").read().replace("!!python/tuple",""); c=yaml.safe_load(y)["model"]
    c["multi_stft_resolutions_window_sizes"]=tuple(c["multi_stft_resolutions_window_sizes"])
    ok=inspect.signature(MelBandRoformer.__init__).parameters; c={k:v for k,v in c.items() if k in ok}
    m=MelBandRoformer(**c); s=torch.load("mdl/m.ckpt",map_location="cpu",weights_only=True); print(m.load_state_dict(s.get("state_dict",s),strict=True)); return m.eval()
def run(m,x48,ov=1.0):
    x=resample_poly(x48,147,160).astype("float32"); C=352800; F=int(ov*44100); H=C-F
    P=np.pad(x,(F,C)); o=np.zeros(len(P)+C,"float32"); W=np.zeros_like(o); w=np.ones(C,"float32"); r=np.linspace(0,1,F+2)[1:-1]; w[:F]=r; w[-F:]=r[::-1]
    with torch.inference_mode(), torch.autocast("cpu",dtype=torch.bfloat16):
        for i in range(0,len(x)+F,H):
            s=P[i:i+C]; s=np.pad(s,(0,C-len(s)))
            y=m(torch.from_numpy(np.stack([s,s]))[None]).squeeze().float().numpy(); y=y.reshape(2,-1).mean(0)[:C]
            o[i:i+len(y)]+=y*w[:len(y)]; W[i:i+len(y)]+=w[:len(y)]
    y=(o/np.maximum(W,1e-6))[F:F+len(x)]
    y=resample_poly(y,160,147); return np.pad(y,(0,max(0,len(x48)-len(y))))[:len(x48)]
if __name__=="__main__":
    a,o,n=sys.argv[1:4]; x,sr=sf.read(a); m=load(int(n)); t=time.time(); y=run(m,x); print("sec",time.time()-t,"for",len(x)/sr)
    L=int(.01*sr); best=max(range(-L,L+1),key=lambda k:np.dot(x[L:-L],y[L+k:len(y)-L+k])) ; print("align samples",best,"rms change dB",20*np.log10(y.std()/x.std()))
    sf.write(o,y,sr,subtype="PCM_24")
