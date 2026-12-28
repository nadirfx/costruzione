# Recorded sounds only (Epidemic Sound, downloaded for this video, not in the repo). One reason per sound: wave -> silence -> hit on the blue word
import numpy as np,subprocess,sys,json,scipy.signal as sg,wave
X,O=sys.argv[1:3];SR=48000;D=15.9;N=int(D*SR);B=np.zeros((N,2));LOG=[]
def ld(n,r=1.):
    a=np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',f'{X}/{n}.mp3','-ac','2','-ar',str(int(SR/r)),'-f','f32le','-'],capture_output=True,check=True).stdout,np.float32).reshape(-1,2).astype(float);return a/np.abs(a).max()
def put(n,at,g,src=0.,dur=None,fi=.005,fo=.05,pan=None,r=1.,hp=0,nome=None,mid=0):
    a=ld(n,r)[int(src*SR):];a=a[:int(dur*SR)] if dur else a;i=int(round(at*SR))
    if i<0:a=a[-i:];i=0
    a=a[:N-i].copy();k,j=int(fi*SR),int(fo*SR);a[:k]*=np.linspace(0,1,k)[:,None];a[-j:]*=(np.linspace(1,0,j)**1.5)[:,None]
    if hp:a=sg.sosfilt(sg.butter(2,hp,'high',fs=SR,output='sos'),a,axis=0)
    if mid:   # body for phone speakers: lift the recorded mids, trim the sub that would eat the headroom
        m=sg.sosfilt(sg.butter(2,[350,5500],'band',fs=SR,output='sos'),a,axis=0);lo=sg.sosfilt(sg.butter(2,90,'low',fs=SR,output='sos'),a,axis=0);k=np.sqrt((a**2).mean()/((m**2).mean()+1e-12));a=(a-.45*lo+m*min(k,14)*mid);a/=np.abs(a).max()+1e-9
    if pan:q=np.linspace(pan[0],pan[1],len(a));a=a.mean(1)[:,None]*np.stack([np.sqrt((1-q)/2),np.sqrt((1+q)/2)],1)*1.3
    B[i:i+len(a)]+=a*g;LOG.append([round(at,2),round(at+len(a)/SR,2),nome or n,'sound'])
io=lambda u:4*u**3 if u<.5 else 1-(-2*u+2)**3/2
def quando(v):
    a,b=0.,1.
    for _ in range(40):
        m=(a+b)/2;a,b=(m,b) if io(m)<v else (a,m)
    return 3.42+.83*a
put('sub',-.30,.95,fo=.9,dur=2.4,mid=0.5,nome='Onda + colpo · realization')
put('tuffo',2.47,.8,mid=0.5,nome='Tuffo nell’orologio',fo=.3,dur=1.7)
put('tic',3.44,.12,dur=1.1,fi=.05,fo=.3,nome='Ticchettio')
for i in range(7):put('spunta',quando(i/7+.01),.16,r=1+.05*i,dur=.4,pan=(np.sin(i/7*6.28)*.6,)*2,nome=f'Giorno {i+1}')
put('colpo',3.69,.42,dur=.9,fo=.5,mid=0.7,nome='Colpo · habits')
put('iride',4.0,.42,src=.8,dur=1.7,fi=.15,fo=.5,mid=0.6,nome='Apertura a iride')
put('neuro',5.12,.75,src=2.2,dur=2.0,fi=.12,fo=.6,mid=0.4,nome='Scariche · thoughts')
put('colpo',5.35,.5,dur=1.1,fo=.6,mid=0.7,nome='Colpo · mental')
put('zoom',6.56,.85,dur=1.4,fo=.3,mid=0.3,nome='Volo dentro la rete')
put('colpo',7.50,.85,dur=1.6,fo=.9,mid=1.2,nome='Colpo · people')
put('passa',7.86,.6,dur=1.5,pan=(.8,-.8),fo=.5,nome='Passaggio')
put('mondo',9.35,.62,src=.1,dur=1.95,fi=.25,fo=.35,mid=0.55,nome='Il mondo sorge')
put('colpo',9.95,.6,dur=1.3,fo=.7,mid=0.7,nome='Colpo · awareness')
put('zoom',11.52,.32,src=.2,dur=1.0,r=1.15,fo=.3,mid=0.3,nome='Riga che cancella')
put('riser',12.55,.95,src=7.63,dur=1.45,fi=.7,fo=.03,nome='Tensione')
put('boom',14.03,1.0,dur=1.87,fo=.9,mid=1.7,nome='BOOM · proactive')
put('sub',13.35,.7,src=.35,dur=2.55,fi=.5,fo=.8,mid=0.5,nome='Sotto il boom')
b=sg.sosfilt(sg.butter(2,32,'high',fs=SR,output='sos'),B,axis=0);b=np.tanh(b*.9)/.9
w=wave.open(O+'/fx.wav','wb');w.setnchannels(2);w.setsampwidth(2);w.setframerate(SR);w.writeframes((b.clip(-1,1)*32767).astype('<i2').tobytes());w.close();LOG.sort();json.dump(LOG,open('suoni.json','w'),ensure_ascii=False);print(len(LOG),'suoni')
