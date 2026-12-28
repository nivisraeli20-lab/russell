from lock import *
from fix import detect
S=lambda q:tuple(int(sum(z>k for *_,z,g in detect(q))) for k in(5,6,7.5,12))
combo=lambda x:fix3(lockfix(x,z1=6.)[0],2)
if __name__=="__main__":
    a=sys.argv[1]
    if a[0]=="s":
        t=int(a[1:]);f=sf.SoundFile("full.wav");sdr=lambda r,y:round(10*np.log10((r**2).sum()/((r-y)**2).sum()),1)
        f.seek(t*sr);x=f.read(20*sr)[:,0];h=firwin2(97,[0,200,800,2500,6500,14000,24000],[0,.9,1.2,.8,.3,0,0],fs=sr);e=np.convolve(x,h)[48:48+len(x)];i=np.arange(len(x));d=(5.6+.6*np.sin(2*np.pi*i/sr/9))/1000*sr
        b=x+.5*np.interp(i-d,i,e);print(a,"bleed",sdr(x,b),"v2",sdr(x,fix3(b)),"combo",sdr(x,combo(b)),"clean v2",sdr(x,fix3(x)),"clean combo",sdr(x,combo(x)))
    else:
        m=sf.read(a+"_orig.wav")[0];v2=sf.read(a+"_t3.wav")[0];y=combo(m);E,A,_=feats(m);P,z=track(A,L=29);act=E>.004;L=z>5;rep=lambda q:gains(q,P,act)[:,L].mean(1).round(2).tolist()
        print(a,"orig",S(m),"v2",S(v2),"combo",S(y),"| residual orig",rep(m),"v2",rep(v2),"combo",rep(y));sf.write(a+"_v3.wav",y,sr,subtype="PCM_24")
