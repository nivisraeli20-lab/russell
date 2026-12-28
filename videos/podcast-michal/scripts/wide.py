import numpy as np,soundfile as sf,sys
sr=48000;x0,_=sf.read("full_v2.wav")
def scan(a,b,win=3.0,hop=1.0,n=24000):
    w=np.hanning(n);N=2*n;f=np.fft.rfftfreq(N,1/sr);B=(f<400)|(f>9000);res=[]
    x=x0[int(a*sr):int(b*sr)]
    for i in range(0,len(x)-int(win*sr)+1,int(hop*sr)):
        m=x[i:i+int(win*sr)];acc=0;k=0
        for j in range(0,len(m)-n+1,n//4):
            s=m[j:j+n]
            if s.std()<.005:continue
            P=np.abs(np.fft.rfft(s*w,N))**2;lp=np.log(P+1e-9);lp-=np.convolve(lp,np.ones(401)/401,"same");lp[B]=0;acc=acc+np.fft.irfft(np.clip(lp,-3,3));k+=1
        if k<3:continue
        c=acc/k*N/(2*(~B).sum());c=c-np.convolve(c,np.ones(31)/31,"same");L=int(.0015*sr);H=int(.2*sr);c=c[L:H];lag=(np.arange(L,H))/48
        # lag-dependent noise normalisation
        for lo,hi in((1.5,3.5),(9,20),(20,50),(50,200)):
            q=(lag>=lo)&(lag<hi);v=c[q];sd=1.4826*np.median(abs(v));jj=v.argmax();res.append((a+i/sr,lo,round(lag[q][jj],2),round(v[jj]/sd,1),round(v[jj],3)))
    return res
if __name__=="__main__":
    for nm,a,b in(("hook",629.4,650.3),("start",199.2,300)):
        r=scan(a,b);print("==",nm)
        for lo in(1.5,9,20,50):
            v=[q for q in r if q[1]==lo];z=np.array([q[3] for q in v]);h=sorted(v,key=lambda q:-q[3])[:9]
            print("lag from",lo,"median z %.1f"%np.median(z),"top:",[(round(float(q[0]-a),1),float(q[2]),float(q[3]),float(q[4])) for q in h])
