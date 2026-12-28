import subprocess,numpy as np
f="out/podcast-full.mp4"
K=[float(l.split(",")[0]) for l in subprocess.run("ffprobe -v error -select_streams v -show_entries packet=pts_time,flags -of csv=p=0 "+f,shell=True,capture_output=True,text=True).stdout.split("\n") if ",K" in l]
x=np.frombuffer(subprocess.run(["ffmpeg","-v","error","-i",f,"-vn","-ac","1","-ar","8000","-f","f32le","-"],stdout=subprocess.PIPE).stdout,np.float32)
lv=lambda t:20*np.log10(np.sqrt((x[int((t-.2)*8000):int((t+.2)*8000)]**2).mean())+1e-7)
c=[min([k for k in K if abs(k-t)<50],key=lv) for t in(920,1840,2759)];print([(k,round(lv(k))) for k in c])
subprocess.run(["ffmpeg","-v","error","-y","-i",f,"-map","0","-c","copy","-f","segment","-segment_times",",".join(map(str,c)),"-reset_timestamps","1","-segment_start_number","1","-segment_format_options","movflags=+faststart","out/podcast-part-%d.mp4"],check=True)
