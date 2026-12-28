import subprocess,numpy as np
def rd(f,a=0):return np.frombuffer(subprocess.run(["ffmpeg","-v","error","-ss",str(a),"-i",f,"-vn","-ac","1","-ar","16000","-f","f32le","-"],stdout=subprocess.PIPE).stdout,np.float32)
o=rd("out/podcast-full.mp4",21);s=rd("full.wav",21+178.4);n=min(len(o),len(s))//8000
L=lambda x:20*np.log10(np.sqrt((x[:n*8000].reshape(n,-1)**2).mean(1))+1e-7)
a,b=L(o),L(s);g=a-b;sp=b>np.percentile(b,30);m=np.median(g[sp]);print("median gain",m)
print("src/out levels 578-608:",[(21+i/2,round(b[i]),round(a[i])) for i in range(int((578-21)*2),int((608-21)*2),2)])
bad=[(21+i/2,round(b[i]),round(a[i])) for i in range(n) if b[i]>np.median(b[sp])-12 and g[i]<m-12];print("lost speech candidates",len(bad),bad[:40])
