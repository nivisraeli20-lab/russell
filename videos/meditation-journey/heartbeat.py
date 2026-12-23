# python3 heartbeat.py track.mp3 out.wav [level_db] : 20 min music + synthesized heart/drum, 60 bpm, locked to the 4/6 breath
import sys,subprocess,wave,numpy as np
SR=44100;N=1200*SR;lvl=10**(float(sys.argv[3] if len(sys.argv)>3 else 0)/20)
def load(f):
    r=subprocess.run(['ffmpeg','-v','error','-i',sys.argv[1],'-t','1200','-af',f,'-ac','2','-ar',str(SR),'-f','f32le','-'],capture_output=True,check=True).stdout
    a=np.frombuffer(r,'f4').reshape(-1,2);return np.pad(a,((0,max(0,N-len(a))),(0,0)))[:N]
ss=lambda a,b,x:(lambda u:u*u*(3-2*u))(np.clip((x-a)/(b-a),0,1))
def thump(f0,f1,dec,amp,skin,seed):
    t=np.arange(int(.75*SR))/SR
    f=f1+(f0-f1)*np.exp(-t/.035);p=2*np.pi*np.cumsum(f)/SR
    e=(1-np.exp(-t/.006))*np.exp(-t/dec)*(1-ss(.6,.75,t))
    b=np.sin(p)+.38*np.sin(2*p+.4)*np.exp(-t/.09)+.14*np.sin(3.1*p)*np.exp(-t/.05)   # harmonics keep it audible on small speakers
    n=np.random.default_rng(seed).standard_normal(len(t));F=np.fft.rfft(n);fr=np.fft.rfftfreq(len(t),1/SR)
    n=np.fft.irfft(F*np.exp(-((fr-260)/170)**2),len(t));n/=np.abs(n).max()
    return amp*(b*e+skin*n*np.exp(-t/.035)*(1-np.exp(-t/.004)))
lub=thump(92,54,.17,1.,.16,1);dub=thump(112,68,.11,.62,.10,2)
hb=np.zeros(N+SR,'f4')
for s in range(238,906):
    p=s%10;br=.5-.5*np.cos(np.pi*p/4) if p<4 else .5+.5*np.cos(np.pi*(p-4)/6)
    g=.88+.12*br                                   # slightly fuller at the top of the breath
    i=s*SR;hb[i:i+len(lub)]+=g*lub;j=i+int(.31*SR);hb[j:j+len(dub)]+=g*dub
hb=hb[:N]
d=int(.11*SR);room=np.zeros((N,2),'f4')            # soft early reflections, wide
for k,(dl,g) in enumerate([(.031,.16),(.047,.13),(.083,.09),(.127,.06)]):
    q=int(dl*SR);room[q:,k%2]+=g*hb[:-q]
t=np.arange(N)/SR
env=ss(238,285,t)*(1-ss(780,905,t))           # in from 4:00, down from 13:00, gone by 15:00
full=load('anull')
q=np.sqrt((full.reshape(-1,SR,2)**2).mean((1,2)));q=np.convolve(np.pad(q,15,'edge'),np.hanning(31)/np.hanning(31).sum(),'valid')
follow=np.interp(t,np.arange(1200)+.5,np.clip((q/np.median(q[240:900]))**.8,.6,1.25))   # sit at a steady distance from the music
heart=(hb[:,None]+room)*(env*lvl*.36*follow)[:,None]
low=load('lowpass=f=110:p=2')
pulse=np.zeros(N,'f4');k=np.exp(-np.arange(int(.6*SR))/SR/.16)*(1-np.exp(-np.arange(int(.6*SR))/SR/.012))
for s in range(238,906):
    for o,g in((0,1),(.31,.6)):
        i=s*SR+int(o*SR);pulse[i:i+len(k)]+=g*k[:max(0,N-i)]
duck=np.clip(env*(.42+.33*pulse),0,.8)             # make room only in the bass, and only while the heart plays
mus=(full-low*duck[:,None])*10**(-3/20)*(ss(0,6,t)*(1-ss(1155,1198,t)))[:,None]
mix=mus+heart;pk=np.abs(mix).max();print('peak',pk)
if pk>.89:
    mix=np.where(np.abs(mix)>.7,np.sign(mix)*(.7+.19*np.tanh((np.abs(mix)-.7)/.19)),mix)
for a in (300,540,720,840,890,950):
    x=slice(a*SR,(a+10)*SR);r=lambda v:round(20*np.log10(np.sqrt((v[x]**2).mean())+1e-9),1);print(a,'music',r(mus),'heart',r(heart),'heart peak',round(20*np.log10(np.abs(heart[x]).max()+1e-9),1),'mix peak',np.abs(mix[x]).max().round(2))
w=wave.open(sys.argv[2],'wb');w.setnchannels(2);w.setsampwidth(2);w.setframerate(SR);w.writeframes((mix*32767).astype('<i2').tobytes());w.close()
