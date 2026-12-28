import subprocess,numpy as np
from concurrent.futures import ThreadPoolExecutor
def rd(f,a,d):return np.frombuffer(subprocess.run(["ffmpeg","-v","error","-ss",str(a),"-t",str(d),"-i",f,"-vn","-ac","1","-ar","16000","-f","f32le","-"],stdout=subprocess.PIPE).stdout,np.float32)
def env(x):return np.sqrt((x[:len(x)//80*80].reshape(-1,80)**2).mean(1)+1e-9)
def fr(f,a):return np.frombuffer(subprocess.run(["ffmpeg","-v","error","-ss",str(a),"-i",f,"-frames:v","1","-vf","scale=64:36","-f","rawvideo","-pix_fmt","gray","-"],stdout=subprocess.PIPE).stdout,np.uint8).astype(float)
H=20.8+.8  # hook length + fade, refined below
def lag(t,o,d=12):
    a=np.log(env(rd("out/podcast-full.mp4",t,d)));b=np.log(env(rd("src.mp4",t-o,d)));n=min(len(a),len(b));a=a[:n]-a[:n].mean();b=b[:n]-b[:n].mean()
    c=np.correlate(a,b,"full")/(np.linalg.norm(a)*np.linalg.norm(b));k=c.argmax();return (k-n+1)*.005,round(float(c[k]),2)
off=3678.48-3856.88
print("offset",off)
def one(t):
    v=[(abs(fr("out/podcast-full.mp4",t)-fr("src.mp4",t-off+s*.04)).mean().round(2)) for s in(-1,0,1)];return t,lag(t,off),v
with ThreadPoolExecutor(4) as p:
    for r in p.map(one,[30,300,700,1100,1500,1900,2300,2700,3100,3500,3660]):print(r)
