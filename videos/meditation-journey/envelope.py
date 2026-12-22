# python3 envelope.py track.mp3 out.env : slow low/high music envelopes (30 per second, float32 pairs)
import sys,subprocess,numpy as np
def band(flt):
    raw=subprocess.run(['ffmpeg','-v','error','-i',sys.argv[1],'-t','1205','-af',flt,'-ac','1','-ar','6000','-f','f32le','-'],capture_output=True,check=True).stdout
    a=np.frombuffer(raw,'f4');a=a[:len(a)//200*200].reshape(-1,200)
    r=np.log10(np.sqrt((a**2).mean(1))+1e-3)
    sm=lambda x,s:np.convolve(np.pad(x,int(4*s),'edge'),(lambda g:g/g.sum())(np.exp(-.5*(np.arange(-int(4*s),int(4*s)+1)/s)**2)),'valid')
    e=sm(r,30)                       # about 1s smoothing: no flicker is possible
    mu=sm(e,900);sd=np.sqrt(sm((e-mu)**2,900))+.02   # relative to the surrounding minute
    return 1/(1+np.exp(-1.3*(e-mu)/sd))
lo=band('lowpass=f=220');hi=band('highpass=f=400,highpass=f=400')
np.stack([lo,hi],1).astype('f4').tofile(sys.argv[2])
print(len(lo)/30,'s; max change per second',np.abs(np.diff(lo)).max()*30,np.abs(np.diff(hi)).max()*30)
