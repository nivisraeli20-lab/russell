import numpy as np,subprocess,json,sys
T={"1":(629.44,683.92),"2":(804.04,887.40),"3":(1219.16,1312.24)}
X={"N":1124,"M":885}
n=sys.argv[1];a,b=T[n];N=round((b-a)*25)
p=subprocess.run(["ffmpeg","-v","error","-threads","1","-ss",str(a),"-t",str(b-a),"-i","src.mp4","-vf","scale=64:36","-f","rawvideo","-pix_fmt","bgr24","-"],stdout=subprocess.PIPE).stdout
F=np.frombuffer(p,np.uint8).reshape(-1,36,64,3);who=["N" if f[22:32,1:10].mean()<110 else "M" for f in F]
runs=[]
for i,w in enumerate(who):
    if not runs or runs[-1][0]!=w:runs.append([w,i,i])
    runs[-1][2]=i
print(n,len(F),N,[(w,s/25,round((e-s+1)/25,2)) for w,s,e in runs])
ex="+".join(f"between(n,{s},{e})*{X[w]-304}" for w,s,e in runs)
subprocess.run(["ffmpeg","-v","error","-y","-ss",str(a),"-t",str(b-a),"-i","src.mp4","-vf",f"crop=608:1080:'{ex}':0,scale=1080:1920:flags=lanczos,setsar=1","-an","-c:v","libx264","-crf","17","-preset","veryfast","-pix_fmt","yuv420p",f"clips/v{n}.mp4"],check=True)
# one tile per shot
s=[(q[1]+q[2])//2 for q in runs][:18]
sel="+".join(f"eq(n,{k})" for k in s)
subprocess.run(["ffmpeg","-v","error","-y","-i",f"clips/v{n}.mp4","-vf",f"select='{sel}',scale=180:-1,tile={len(s)}x1","-fps_mode","vfr","-frames:v","1",f"clips/s{n}.jpg"],check=True)
