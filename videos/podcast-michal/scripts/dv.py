import derev,sys,soundfile as sf,numpy as np
nm,a,b=sys.argv[1],float(sys.argv[2]),float(sys.argv[3]);x,sr=sf.read(f"x_{nm}.wav");a0=max(0,int((a-1.5)*sr));b0=min(len(x),int((b+1.5)*sr));s=x[a0:b0]
m=derev.load(2);g=.9/abs(s).max();y=derev.run(m,s*g)/g;y=y[int(a*sr)-a0:][:int(b*sr)-int(a*sr)];sf.write(f"d_{nm}_{int(a)}.wav",y,sr,subtype="PCM_24")
r=x[int(a*sr):int(b*sr)][:len(y)]-y;q=x[int(a*sr):int(a*sr)+len(y)]
print(nm,a,"removed per sec",[int(20*np.log10(r[i:i+sr].std()/(q[i:i+sr].std()+1e-9)+1e-9)) for i in range(0,len(y)-sr+1,sr)])
