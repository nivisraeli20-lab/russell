import cv2,numpy as np,subprocess,sys,json
cv2.setNumThreads(2);n=sys.argv[1]
W,H=540,960;p=subprocess.run(["ffmpeg","-v","error","-i",f"out/reel-{n}.mp4","-vf",f"fps=12.5,scale={W}:{H}","-f","rawvideo","-pix_fmt","bgr24","-"],stdout=subprocess.PIPE).stdout
F=np.frombuffer(p,np.uint8).reshape(-1,H,W,3);d=cv2.FaceDetectorYN.create("yunet.onnx","",(W,H),.6);R=[]
for i,f in enumerate(F):
    _,q=d.detect(f)
    if q is None:R.append((i*.08,None));continue
    b=max(q,key=lambda v:v[2]*v[3]);eye=(b[5]+b[7])/2;mouth=(b[11]+b[13])/2
    R.append((round(i*.08,2),round(float(b[1]+b[3])*2),round(float(mouth)*2),round(float(mouth+.62*(mouth-eye))*2)))
json.dump(R,open(f"chin{n}.json","w"));ok=[r for r in R if r[1]];print("found",len(ok),len(R))
for k,l in((1,"box bottom"),(2,"mouth"),(3,"chin est")):print(l,np.percentile([r[k] for r in ok],[1,50,95,99,100]).round())
