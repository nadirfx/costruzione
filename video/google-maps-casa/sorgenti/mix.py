# Cinema sound from recorded effects only (Epidemic Sound, never committed). Music: "Inspired", Kevin MacLeod (incompetech.com), CC BY 4.0.
# usage: python3 mix.py <folder with the effects> <Inspired.mp3>
import numpy as np,wave,sys,subprocess,json,re
from scipy.signal import butter,sosfilt
S=sys.argv[1];O=sys.argv[3];SR=48000;D=json.load(open('progetto.json'))['dur'];N=int(D*SR);out=np.zeros((N,2))
def wav(f):
    w=wave.open(f);return np.frombuffer(w.readframes(w.getnframes()),'<i2').reshape(-1,2)/32768.
def scrivi(f,a):
    w=wave.open(f,'wb');w.setparams((2,2,SR,0,'NONE',''));w.writeframes((np.clip(a,-1,1)*32767).astype('<i2').tobytes());w.close()
def rd(n):
    a=wav(f'{S}/{n}.wav');e=np.abs(a).max(1);on=np.where(e>.03*e.max())[0];return a[on[0]:]/e.max()
C={n:rd(n) for n in('hit','notif','whoosh','swoosh','riser','tick','click','shimmer','amb','pop','coin')}
# story time -> film time (same curve as TAU in pezzi/1-percorso.js): times below are story times
_f=np.linspace(0,D,20000);_u=np.clip((_f-14)/2.6,0,1);_t=_f-1-1.3*_u*_u*(3-2*_u);F=lambda t:float(np.interp(t,_t,_f))
picco={n:int(np.argmax(np.convolve(np.abs(C[n]).max(1),np.ones(960)/960,'same'))) for n in C}
def put(n,t,db,pan=0,k=1.,dur=None,fine=False,piccoT=False,fo=.08,rev=False,lp=0):
    a=C[n];t=F(t)
    if k!=1:q=np.arange(0,len(a)-1,k);a=np.stack([np.interp(q,np.arange(len(a)),a[:,c]) for c in(0,1)],1)
    if dur:a=a[:int(dur*SR)].copy()
    a=a.copy();f=min(len(a),int(fo*SR));a[-f:]*=np.linspace(1,0,f)[:,None]
    if rev:a=a[::-1].copy();fine=True
    if lp:a=sosfilt(butter(2,lp,output='sos',fs=SR),a,axis=0)
    i=int(t*SR)-(len(a) if fine else int(picco[n]/k) if piccoT else 0)
    if i<0:a=a[-i:];i=0
    a=a[:max(0,N-i)];g=10**(db/20);out[i:i+len(a)]+=a*g*np.array([min(1,1-pan),min(1,1+pan)])
def strato(n,a,b,db,da=.4,fb=.5,off=5.,lp=0):  # a bed of real sound between two story times
    a,b=F(a),F(b);x=wav(f'{S}/{n}.wav')[int(off*SR):][:int((b-a)*SR)].copy();x/=np.sqrt((x**2).mean())+1e-9
    if lp:x=sosfilt(butter(2,lp,output='sos',fs=SR),x,axis=0)
    p=int(da*SR);q=int(fb*SR);x[:p]*=np.linspace(0,1,p)[:,None];x[-q:]*=np.linspace(1,0,q)[:,None];i=int(a*SR);x=x[:N-i];out[i:i+len(x)]+=x*10**(db/20)
# the square is alive, one question, and the city is sucked away
strato('piazza',-1,.16,-25,.02,.35);put('hit',-.50,-9,k=1.12);put('swoosh',-.56,-15)
put('riser',.02,-13,fine=True,dur=.8);put('whoosh',.13,-6,piccoT=True,k=.95);put('hit',.27,-1.5,k=.92);put('amb',.3,-25,dur=1.6,fo=.5)
for j in range(3):put('tick',.42+j*.4,-22,dur=.3,k=.8);put('pop',.44+j*.4,-24,k=.6,dur=.3)
put('shimmer',.72,-21,k=.9);put('riser',1.6,-14,fine=True,dur=.9)
# the wave: buildings, people and birds come back
put('whoosh',1.72,-5,piccoT=True,k=.85);put('hit',1.67,-2,k=.92);put('shimmer',1.75,-16)
for j in range(16):put('pop',1.86+j*.06+.02*np.sin(j*3),-25+2*np.sin(j),pan=.7*np.sin(j*2.4),k=.75+.05*j,dur=.25)
put('hit',2.42,-9,k=1.12);strato('stormo',1.85,4.6,-24,.25,1.4,3.);strato('piazza',2.0,13.5,-29,1.0,1.2,20.)
# search
put('swoosh',3.74,-15);
for j in range(14):put('click' if j%3 else 'tick',4.04+j*.06,-21+1.5*np.sin(j*5),k=1.2+.12*np.sin(j*7),dur=.09,fo=.02)
put('pop',4.84,-14);put('swoosh',5.1,-23);put('click',5.42,-6,dur=.25);put('coin',5.46,-17)
# the route lights up, the flight
put('riser',5.86,-18,fine=True,dur=.5);put('whoosh',6.12,-7,piccoT=True,k=1.05);put('hit',6.17,-7,k=1.05);put('shimmer',6.2,-17)
put('swoosh',7.28,-15,pan=-.3);put('swoosh',6.8,-20,pan=.3)
put('whoosh',7.75,-12,piccoT=True,k=.8,pan=-.35);put('whoosh',8.45,-9,piccoT=True,k=.9,pan=.35);put('whoosh',9.05,-12,piccoT=True,k=1.1,pan=-.2)
for t in(7.45,8.12,8.42,8.72,9.0,9.3):put('tick',t,-19,dur=.25)
# wrong turn, new route
put('hit',9.68,-6,k=.80);put('notif',9.72,-12,k=.72,dur=.5)
for j in range(3):put('tick',9.92+j*.11,-18,k=1.3,dur=.1)
put('riser',10.26,-17,fine=True,dur=.45);put('notif',10.3,-9,k=1.12);put('whoosh',10.45,-10,piccoT=True,k=1.15);put('hit',10.34,-10,k=1.15)
put('swoosh',11.45,-17);put('tick',12.0,-19,dur=.25)
# home
put('swoosh',12.72,-14,k=.9);put('hit',12.94,-2.5,k=1.0);put('notif',12.98,-12);put('shimmer',13.0,-14)
# sunset: the flock turns over the roofs, the windows light up one by one
strato('stormo',13.0,14.5,-23,.6,.9,9.);strato('notte',13.2,14.75,-27,.8,.8,8.)
for j in range(34):put('click' if j%3 else 'pop',13.32+1.0*(j/34)**.85,-27+2*np.sin(j*3.1),pan=.75*np.sin(j*2.7),k=1.35+.4*np.sin(j*1.7)**2,dur=.12,fo=.05)
put('shimmer',13.55,-17,k=.85)
# up through the clouds, to the planet
strato('vento',14.2,16.1,-20,.7,.7,30.);put('riser',16.1,-10,fine=True,dur=2.5);put('whoosh',14.62,-9,piccoT=True,k=.75);put('whoosh',15.05,-10,piccoT=True,k=.95,pan=-.3);put('whoosh',15.6,-8,piccoT=True,k=.7,pan=.3);put('hit',16.17,-3,k=.88)
for j in range(26):put('pop' if j%2 else 'notif',16.45+j*.082,-29+2*np.sin(j*2),pan=.8*np.sin(j*1.9),k=1.1+.35*np.sin(j*1.3)**2,dur=.3)
put('hit',16.67,-9,k=1.1)
# every dot becomes the pin
put('riser',19.75,-12,fine=True,dur=1.3);put('whoosh',19.15,-7,piccoT=True,k=.85)
for j in range(20):put('pop',18.9+.9*(j/20)**.7,-26+j*.25,pan=.6*np.sin(j*2.2),k=.8+.04*j,dur=.2)
put('hit',19.92,-1.5,k=.95);put('shimmer',19.95,-12);put('swoosh',20.0,-17);put('hit',20.8,-10,k=1.15);put('notif',21.2,-18)
f=int(.35*SR);out[-f:]*=np.linspace(1,0,f)[:,None];scrivi(f'{O}/raw.wav',out/np.abs(out).max()*.9)
def lufs(p):
    e=subprocess.run(['ffmpeg','-hide_banner','-nostats','-i',p,'-af','ebur128=peak=true','-f','null','-'],capture_output=True,text=True).stderr;return float(re.findall(r'I:\s+(-?[\d.]+) LUFS',e)[-1]),float(re.findall(r'Peak:\s+(-?[\d.]+)',e)[-1])
def finisci(src,dst):
    g=-14-lufs(src)[0]
    for _ in range(3):
        subprocess.run(['ffmpeg','-v','error','-y','-i',src,'-af',f'volume={g}dB,aresample=192000,alimiter=limit=0.84:attack=2:release=80:level=0,aresample=48000',dst],check=True);i,p=lufs(dst);g+=-14-i
    print(dst,'LUFS',i,'picco',p,'guadagno',round(g,1))
finisci(f'{O}/raw.wav','voce/solo-effetti.wav')
# the music follows the story: bright city, silence when lost, back with the wave, muffled on the wrong street, wide open over the planet
subprocess.run(['ffmpeg','-v','error','-y','-ss','64.0','-t',str(D),'-i',sys.argv[2],'-ac','2','-ar','48000',f'{O}/m0.wav'],check=True);m=wav(f'{O}/m0.wav');m=np.pad(m,((0,max(0,N-len(m))),(0,0)))[:N];t=np.arange(N)/SR
cupo=sosfilt(butter(4,420,output='sos',fs=SR),m,axis=0);cv=lambda K:np.interp(t,[F(k[0]) for k in K],[k[1] for k in K])
vol=cv([(-1,.85),(-.1,.9),(.26,0),(1.0,0),(1.6,.28),(1.67,1),(3.6,.95),(5.7,.9),(6.1,1),(9.6,1),(9.7,.75),(10.2,.75),(10.32,1),(13.1,.95),(13.5,.62),(14.2,.62),(16.1,.85),(16.18,1.22),(18.5,1.2),(19.2,.95),(19.9,1.2),(21.6,1.1),(23,0)]);ap=cv([(-1,1),(-.12,1),(.2,0),(1.6,0),(1.68,1),(3.55,1),(3.9,.55),(5.7,.6),(6.1,1),(9.6,1),(9.7,0),(10.2,.05),(10.34,1),(13.1,1),(13.6,.45),(14.2,.12),(15.9,.45),(16.17,1),(18.5,1),(19.3,.35),(19.9,1),(23,1)])
m=(cupo*(1-ap)[:,None]*1.15+m*ap[:,None])*vol[:,None];scrivi(f'{O}/m1.wav',m*.8);m=m*.8*10**((-18.5-lufs(f'{O}/m1.wav')[0])/20)
e=wav('voce/solo-effetti.wav')[:N];e=np.pad(e,((0,N-len(e)),(0,0)));b=240;p=np.abs(e[:N//b*b]).max(1).reshape(-1,b).max(1);v=0;E=[]
for q in p:v=q if q>v else v*np.exp(-b/(.22*SR));E.append(v)
d=np.maximum(0,20*np.log10(np.array(E)+1e-6)+21)*.45;G=np.interp(np.arange(N),np.arange(len(d))*b,10**(-d/20));scrivi(f'{O}/insieme.wav',(m*G[:,None]*1.5+e)*.5);finisci(f'{O}/insieme.wav','voce/mix.wav')
x=wav('voce/mix.wav').mean(1);print('dB ogni secondo',[round(20*np.log10(np.sqrt((x[i:i+SR]**2).mean())+1e-6)) for i in range(0,len(x)-SR//2,SR)]);dB=lambda y:20*np.log10(np.sqrt((y**2).mean())+1e-9);print('musica meno effetti',round(dB(m*G[:,None]*1.5)-dB(e),1))
