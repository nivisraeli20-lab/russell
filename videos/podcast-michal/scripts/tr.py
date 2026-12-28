import numpy as np, soundfile as sf, json, sys
from multiprocessing import Pool
M="/root/.cache/huggingface/hub/models--ivrit-ai--whisper-large-v3-turbo-ct2/snapshots/72ad623a37947395efcc3933132353790e5a12f5"
x,sr=sf.read("mono16.wav",dtype="float32"); N=16
def cut(t):
    a=int((t-10)*sr); h=sr//5; e=[float((x[a+i*h:a+i*h+h*2]**2).mean()) for i in range(100)]
    return a+(int(np.argmin(e))+1)*h
D=len(x)/sr; C=[0]+[cut(D*i/N) for i in range(1,N)]+[len(x)]
m=None
def init():
    global m
    from faster_whisper import WhisperModel
    m=WhisperModel(M,device="cpu",compute_type="int8",cpu_threads=1)
def go(i):
    seg,_=m.transcribe(x[C[i]:C[i+1]],language="he",word_timestamps=True,beam_size=2,condition_on_previous_text=False,vad_filter=True)
    o=C[i]/sr
    r=[dict(s=s.start+o,e=s.end+o,t=s.text,w=[(w.start+o,w.end+o,w.word) for w in s.words]) for s in seg]
    json.dump(r,open(f"tr{i:02d}.json","w"),ensure_ascii=False); print(i,round(o),len(r),flush=True)
if __name__=="__main__":
    with Pool(3,init) as p: list(p.imap_unordered(go,range(N),chunksize=1))
    print("ALL DONE")
