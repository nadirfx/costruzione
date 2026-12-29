# Cinema sound from recorded effects only (Epidemic Sound, downloaded again for every film, never committed).
import numpy as np,wave,sys,subprocess,json,re
S=sys.argv[1];SR=48000;D=json.load(open('progetto.json'))['dur'];N=int(D*SR);out=np.zeros((N,2))
def rd(n):
    w=wave.open(f'{S}/{n}.wav');a=np.frombuffer(w.readframes(w.getnframes()),'<i2').reshape(-1,2)/32768.;e=np.abs(a).max(1);on=np.where(e>.03*e.max())[0];return a[on[0]:]/e.max()
C={n:rd(n) for n in('hit','notif','whoosh','swoosh','riser','tick','click','shimmer','amb','pop','coin')}
picco={n:int(np.argmax(np.convolve(np.abs(C[n]).max(1),np.ones(960)/960,'same'))) for n in C}
def put(n,t,db,pan=0,k=1.,dur=None,fine=False,piccoT=False,fo=.08):
    a=C[n]
    if k!=1:q=np.arange(0,len(a)-1,k);a=np.stack([np.interp(q,np.arange(len(a)),a[:,c]) for c in(0,1)],1)
    if dur:a=a[:int(dur*SR)].copy()
    a=a.copy();f=min(len(a),int(fo*SR));a[-f:]*=np.linspace(1,0,f)[:,None]
    t-=.9
    i=int(t*SR)-(len(a) if fine else int(picco[n]/k) if piccoT else 0)
    if i<0:a=a[-i:];i=0
    a=a[:max(0,N-i)];g=10**(db/20);out[i:i+len(a)]+=a*g*np.array([min(1,1-pan),min(1,1+pan)])
put('amb',0,-30,dur=5.4,fo=.6)
put('swoosh',1.72,-17);put('notif',1.93,-9);put('hit',2.02,-4)
n=84
for i in range(1,n+1):
    t=2.6+2.35*(i/n)**.62
    if i<14 or i%3==0:put('pop' if i%2 else 'notif',t,-21+5*(i/n),pan=.7*np.sin(i*2.3),k=1+.35*(i/n)+.06*np.sin(i),dur=.35)
for j in range(9):put('tick',2.62+j*.28,-27+j*.9,dur=.28,k=1+j*.05,fo=.02)
put('riser',5.25,-13,fine=True,dur=2.6);put('whoosh',5.45,-6,piccoT=True);put('hit',5.98,-6,k=1.08)
for j in range(12):put('pop',5.9+j*.2,-25+j*.4,k=1+j*.045,dur=.2,pan=-.3+j*.05)
put('coin',8.25,-15);put('whoosh',8.75,-12,piccoT=True,k=.92)
for t,p in((8.78,-.5),(8.92,.5),(9.1,0),(9.26,0)):put('swoosh',t,-19,pan=p)
put('click',10.2,-6,dur=.25)
for j in range(3):put('pop',10.34+j*.07,-15,k=1+j*.12,dur=.3)
put('whoosh',10.78,-6,piccoT=True,k=.95)
V=re.findall(r"\['(\w+)','(\w+)',([\d.]+),([\d.]+)\]",open('comune.js').read())
for i,(a,b,t,d) in enumerate(V):
    t=float(t);d=float(d);p=.55*np.sin(i*2.1);put('swoosh',t+.12,-20+(3 if i==0 else 0),pan=p,k=.9+.03*i);put('notif' if i==0 else 'pop',t+d*.93,-13 if i==0 else -17,pan=p,k=1+.02*i,dur=.5)
put('hit',12.62,-4.5);put('riser',16.5,-13,fine=True,dur=2.4);put('whoosh',16.62,-6,piccoT=True,k=.9);put('hit',16.78,-2.5,k=.94);put('shimmer',16.85,-15)
put('swoosh',17.1,-20);put('swoosh',17.0,-16);put('hit',17.7,-9,k=1.15);put('notif',18.6,-17)
f=int(.35*SR);out[-f:]*=np.linspace(1,0,f)[:,None]
w=wave.open(f'{S}/raw.wav','wb');w.setparams((2,2,SR,0,'NONE',''));w.writeframes((np.clip(out/np.abs(out).max()*.9,-1,1)*32767).astype('<i2').tobytes());w.close()
def lufs(p):
    e=subprocess.run(['ffmpeg','-hide_banner','-nostats','-i',p,'-af','ebur128=peak=true','-f','null','-'],capture_output=True,text=True).stderr;return float(re.findall(r'I:\s+(-?[\d.]+) LUFS',e)[-1]),float(re.findall(r'Peak:\s+(-?[\d.]+)',e)[-1])
g=-14-lufs(f'{S}/raw.wav')[0];p0=lufs(f'{S}/raw.wav')[1]
for _ in range(3):
    subprocess.run(['ffmpeg','-v','error','-y','-i',f'{S}/raw.wav','-af',f'volume={g}dB,aresample=192000,alimiter=limit=0.84:attack=2:release=80:level=0,aresample=48000','voce/mix.wav']);i,p=lufs('voce/mix.wav');g+=-14-i
print('LUFS',i,'picco',p,'riduzione limitatore dB',round(p0+g-p,1))
# music under the effects: "The Lift" by Kevin MacLeod (incompetech.com), CC BY 4.0; its drop lands on the dive into the chart (4.55 s)
if len(sys.argv)>2:
    import shutil;shutil.copy('voce/mix.wav','voce/solo-effetti.wav')
    subprocess.run(['ffmpeg','-v','error','-y','-ss','313.12','-t',str(D),'-i',sys.argv[2],'-ac','2','-ar','48000','-af',f'afade=t=in:d=0.25,afade=t=out:st={D-1.3}:d=1.3',f'{S}/musica.wav'],check=True)
    def wav(f):
        w=wave.open(f);return np.frombuffer(w.readframes(w.getnframes()),'<i2').reshape(-1,2)/32768.
    m=wav(f'{S}/musica.wav')*10**((-18.5-lufs(f'{S}/musica.wav')[0])/20);e=wav('voce/solo-effetti.wav');n=min(len(m),len(e));m,e=m[:n],e[:n]
    # duck: the music steps back while a hit plays (fast down, slow up), 4:1 above -21 dB
    b=240;p=np.abs(e[:n//b*b]).max(1).reshape(-1,b).max(1);v=0;E=[]
    for q in p:v=q if q>v else v*np.exp(-b/(.22*SR));E.append(v)
    d=np.maximum(0,20*np.log10(np.array(E)+1e-6)+21)*.75*.6;G=np.interp(np.arange(n),np.arange(len(d))*b,10**(-d/20));y=(m*G[:,None]+e)*.5
    w=wave.open(f'{S}/insieme.wav','wb');w.setparams((2,2,SR,0,'NONE',''));w.writeframes((np.clip(y,-1,1)*32767).astype('<i2').tobytes());w.close();g=6
    for _ in range(3):
        subprocess.run(['ffmpeg','-v','error','-y','-i',f'{S}/insieme.wav','-af',f'volume={g}dB,aresample=192000,alimiter=limit=0.84:attack=2:release=80:level=0,aresample=48000','voce/mix.wav'],check=True);i,p=lufs('voce/mix.wav');g+=-14-i
    print('con musica',i,p,'guadagno',round(g,1))
    r=lambda f:np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',f,'-ac','1','-ar','8000','-f','f32le','-'],capture_output=True).stdout,'<f4')
    x=r('voce/mix.wav');print('dB ogni secondo',[round(20*np.log10(np.sqrt((x[i:i+8000]**2).mean())+1e-6)) for i in range(0,len(x)-4000,8000)])
