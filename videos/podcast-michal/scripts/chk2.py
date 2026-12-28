from faster_whisper import WhisperModel
import glob,subprocess,numpy as np
f="out/podcast-full.mp4"
x=np.frombuffer(subprocess.run(["ffmpeg","-v","error","-i",f,"-vn","-ac","1","-ar","16000","-f","f32le","-"],stdout=subprocess.PIPE).stdout,np.float32)
print("len",len(x)/16000,"peak",abs(x).max());d=20*np.log10(np.sqrt((x[:len(x)//16000*16000].reshape(-1,16000)**2).mean(1))+1e-7)
mi=[round(float(10*np.log10((10**(d[i:i+300]/10)).mean())),1) for i in range(0,len(d),300)];print("level per 5min",mi)
q=d<-55;r=0;L=[]
for i,v in enumerate(q):
    r=r+1 if v else 0
    if r==3:L.append(i-2)
print("silences 3s+",L)
m=WhisperModel(glob.glob('/root/.cache/huggingface/hub/models--ivrit-ai*/snapshots/*')[0],compute_type='int8',cpu_threads=4)
for a,b in((14,30),(1800,1815),(3662,3678.48)):print(a," ".join(s.text.strip() for s in m.transcribe(x[int(a*16000):int(b*16000)],language="he",beam_size=5)[0]),flush=True)
