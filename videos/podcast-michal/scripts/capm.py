# capm.py N : captions for reel N, one line, below the chin of whoever is on screen
import sys,json,subprocess,math,re,importlib,os,numpy as np,cv2
cv2.setNumThreads(1);n=sys.argv[1];m=importlib.import_module("cap"+n);C=m.CAPS;d="cap"+n+"d";os.makedirs(d,exist_ok=True)
for q in("heebo-he","heebo-lat"):subprocess.run(["cp",f"cap/{q}.woff2",d])
open(d+"/blank.html","w").write("<!doctype html><html><head></head><body></body></html>");json.dump([(t,s) for _,t,s in C],open(d+"/caps.json","w"),ensure_ascii=False)
open(f"capr{n}.js","w").write(open("capr.js").read().replace("cap/",d+"/"));r=subprocess.run(["node",f"capr{n}.js"],capture_output=True,text=True);assert r.returncode==0,r.stderr
print("small lines:",[l for l in r.stdout.split("\n") if l and int(l.split()[1])<66])
SIL=eval(open(f"rw{n}.txt").read().split("SIL ")[1]);CH=[q for q in json.load(open(f"chin{n}.json")) if q[1] and q[1]<1200]
Y0=1105-240;lay=[];g=[];ST=[next((y for x,y in SIL if x-.02<=a<y-.05),a) for a,_,_ in C]
for i,(a,t,s) in enumerate(C):
    e=ST[i+1] if i+1<len(C) else m.END
    for x,y in SIL:
        if x-.02<=a<y-.05:print("start moved",a,y,t);a=y   # never before the word is said
        if y-x>.55 and a+.2<x<e:e=min(e,x+.35)
    T=[cv2.imread(f"{d}/{i}{k}.png",-1).astype("float32") for k in"st"];al=np.zeros((480,1080,1),"float32");c=np.zeros((480,1080,3),"float32")
    for q in T:qa=q[:,:,3:]/255;c=c*(1-qa)+q[:,:,:3]*qa;al=al+qa-al*qa
    ys=np.where(T[1][:,:,3].max(1)>40)[0];g.append((Y0+ys[0]-max(r[1] for r in CH if a-.05<=r[0]<=e+.05),t))
    lay.append((math.ceil(a*25-1e-6),round(e*25),c,al))
print("min gaps",sorted(g)[:3],"shortest",sorted((round((e-a)/25,2),C[i][1]) for i,(a,e,_,_) in enumerate(lay))[:4],flush=True);assert min(g)[0]>=20
W,H=1080,1920
TT={"1":(629.44,683.92),"2":(804.04,887.40),"3":(1219.16,1312.24)}[n];XX={"N":1124,"M":885}
p=subprocess.run(["ffmpeg","-v","error","-ss",str(TT[0]),"-t",str(TT[1]-TT[0]),"-i","src.mp4","-vf","scale=64:36","-f","rawvideo","-pix_fmt","bgr24","-"],stdout=subprocess.PIPE).stdout
runs=[]
for i,f in enumerate(np.frombuffer(p,np.uint8).reshape(-1,36,64,3)):
    q="N" if f[22:32,1:10].mean()<110 else "M"
    if not runs or runs[-1][0]!=q:runs.append([q,i,i])
    runs[-1][2]=i
ex="+".join(f"between(n,{s},{e})*{XX[q]-304}" for q,s,e in runs)
r=subprocess.Popen(["ffmpeg","-v","error","-ss",str(TT[0]),"-t",str(TT[1]-TT[0]),"-i","src.mp4","-vf",f"crop=608:1080:'{ex}':0,scale=1080:1920:flags=lanczos,setsar=1","-f","rawvideo","-pix_fmt","bgr24","-"],stdout=subprocess.PIPE)
w=subprocess.Popen(["ffmpeg","-v","error","-y","-f","rawvideo","-pix_fmt","bgr24","-s","1080x1920","-r","25","-i","-","-i",f"out/reel-{n}.mp4","-map","0:v","-map","1:a","-c:a","copy","-vf","scale=out_color_matrix=bt709:out_range=tv,setsar=1","-c:v","libx264","-crf","15","-preset","veryfast","-threads","2","-pix_fmt","yuv420p","-colorspace","bt709","-color_primaries","bt709","-color_trc","bt709","-movflags","+faststart",f"out/reel-{n}-captions.mp4"],stdin=subprocess.PIPE)
k=0
while True:
    b=r.stdout.read(W*H*3)
    if len(b)<W*H*3:break
    f=np.frombuffer(b,np.uint8).reshape(H,W,3).copy()
    for a,e,c,al in lay:
        if a<=k<e:
            v=1 if a==0 else min(1,(k-a+1)/3);f[Y0:Y0+480]=np.clip(f[Y0:Y0+480].astype("float32")*(1-al*v)+c*v+.5,0,255);break
    w.stdin.write(f.tobytes());k+=1
w.stdin.close();w.wait();print("DONE",k,w.returncode)
