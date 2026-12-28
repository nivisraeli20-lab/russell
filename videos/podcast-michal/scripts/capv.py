import sys,json,subprocess,numpy as np,cv2
from cap1 import CAPS
open("cap/blank.html","w").write("<!doctype html><html><head></head><body></body></html>")
json.dump([(t,s) for _,t,s,_ in CAPS],open("cap/caps.json","w"),ensure_ascii=False);print(subprocess.run(["node","capr.js"],capture_output=True,text=True).stdout)
CH=json.load(open('chin1.json'))
Y0=int(sys.argv[1])-240;out=sys.argv[2];lay=[]
for i,(a,t,s,e) in enumerate(CAPS):
    e=e if e else CAPS[i+1][0];T=[cv2.imread(f"cap/{i}{k}.png",-1).astype("float32") for k in"st"]
    al=np.zeros((480,1080,1),"float32");c=np.zeros((480,1080,3),"float32")
    for q in T:
        qa=q[:,:,3:]/255;c=c*(1-qa)+q[:,:,:3]*qa;al=al+qa-al*qa   # premultiplied
    import math
    
    ys=np.where(T[1][:,:,3].max(1)>40)[0];top=Y0+ys[0];bot=Y0+ys[-1]
    ch=[r[1] for r in CH if r[1] and a-.05<=r[0]<=e+.05];gap=top-max(ch);print("%5.1f chin %d text %d-%d gap %d %s"%(a,max(ch),top,bot,gap,t));assert gap>=20
    lay.append((math.ceil(a*25-1e-6),round(e*25),c,al))
W,H=1080,1920;N=1362
r=subprocess.Popen(["ffmpeg","-v","error","-ss","629.44","-t","54.48","-i","src.mp4","-vf","crop=608:1080:820:0,scale=1080:1920:flags=lanczos","-f","rawvideo","-pix_fmt","bgr24","-"],stdout=subprocess.PIPE)
w=subprocess.Popen(["ffmpeg","-v","error","-y","-f","rawvideo","-pix_fmt","bgr24","-s","1080x1920","-r","25","-i","-","-i","out/reel-1.mp4","-map","0:v","-map","1:a","-c:a","copy","-vf","scale=out_color_matrix=bt709:out_range=tv,setsar=1","-c:v","libx264","-crf","15","-preset","veryfast","-pix_fmt","yuv420p","-colorspace","bt709","-color_primaries","bt709","-color_trc","bt709","-movflags","+faststart",out],stdin=subprocess.PIPE)
n=0
while True:
    b=r.stdout.read(W*H*3)
    if len(b)<W*H*3:break
    f=np.frombuffer(b,np.uint8).reshape(H,W,3).copy()
    for a,e,c,al in lay:
        if a<=n<e:
            k=min(1,(n-a+1)/3) if n>2 or a>0 else 1;z=f[Y0:Y0+480].astype("float32");f[Y0:Y0+480]=np.clip(z*(1-al*k)+c*k+.5,0,255);break
    w.stdin.write(f.tobytes());n+=1
w.stdin.close();w.wait();print("frames",n)
