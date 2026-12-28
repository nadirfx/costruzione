# Recorded sounds only (Epidemic Sound, downloaded for this video, not in the repo). One reason per sound: wave -> silence -> hit on the blue word
import numpy as np,subprocess,sys,json,scipy.signal as sg,wave
X,O=sys.argv[1:3];SR=48000;D=18.6;N=int(D*SR);B=np.zeros((N,2));LOG=[]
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

# one wave opens the film, then silence under the voice; big hits only on wall and information
put('passa',1.55,.42,dur=1.1,fi=.1,fo=.4,pan=(-.6,.6),nome='Aria · go far')
put('colpo',2.11,.55,dur=1.3,fo=.7,mid=.8,nome='Colpo · go far')
put('riser',2.75,.34,src=2.35,dur=1.05,fi=.35,fo=.05,nome='Tensione · cassaforte')
put('porta',3.76,.55,dur=.55,fo=.25,mid=.5,nome='Scatto · insider')
put('porta',4.33,.75,dur=1.1,fo=.6,mid=.6,r=.9,nome='Scatto · knowledge')
put('whoosh',4.86,.40,src=.75,dur=.9,fi=.08,fo=.3,pan=(.7,-.7),nome='Cambio camera')
for k in range(5):put('muro',5.98+k*.15,.13+.045*k,dur=.22,fo=.12,mid=.4,r=1.15-.06*k,pan=((-1)**k*.6,)*2,nome='Mattoni')
put('boom',6.74,1.0,dur=2.0,fo=1.2,mid=1.4,nome='BOOM · wall')
put('muro',6.76,.6,dur=1.0,fo=.6,mid=.6,nome='Il muro si chiude')
put('muro',8.46,.55,dur=1.1,fi=.02,fo=.6,mid=.5,r=.85,nome='Il muro crolla')
put('monete',9.0,.62,dur=1.25,fi=.03,fo=.5,mid=.3,nome='Monete')
put('colpo',9.02,.5,dur=.9,fo=.5,mid=.8,nome='Colpo · pay to play')
put('whoosh',9.74,.40,src=.75,dur=.9,fi=.08,fo=.3,pan=(-.7,.7),nome='Cambio camera')
put('luce',10.62,.38,dur=1.5,fi=.2,fo=.6,nome='Lezioni che si accendono')
put('colpo',11.13,.55,dur=.8,fo=.5,mid=.8,nome='Colpo · learn')
put('passa',12.02,.7,dur=1.1,fi=.05,fo=.35,nome='Tuffo nella scala')
for k,a in enumerate([12.99,13.30,13.56,13.85,14.11]):put('colpo',a,.20+.03*k,dur=.3,fo=.2,mid=1.0,r=1+.09*k,nome=f'Gradino {k+1}')
put('colpo',13.74,.6,dur=1.1,fo=.7,mid=.8,nome='Colpo · ranks')
put('riser',14.55,.62,src=.65,dur=2.7,fi=.6,fo=.03,nome='Il tempo accelera')
put('muro',16.52,.5,dur=.5,fo=.25,mid=.5,nome='Il muro torna')
put('rewind',16.98,.16,src=.3,dur=.26,fi=.1,fo=.02,nome='Aspirata')
put('boom',17.23,1.0,dur=1.37,fo=.8,mid=1.6,nome='BOOM · information')
put('muro',17.24,.65,dur=1.2,fo=.8,mid=.6,nome='Mattoni che esplodono')
put('luce',17.3,.42,src=.8,dur=1.3,fi=.05,fo=.9,nome='Luce')
b=sg.sosfilt(sg.butter(2,32,'high',fs=SR,output='sos'),B,axis=0);b=np.tanh(b*.9)/.9
w=wave.open(O+'/fx.wav','wb');w.setnchannels(2);w.setsampwidth(2);w.setframerate(SR);w.writeframes((b.clip(-1,1)*32767).astype('<i2').tobytes());w.close();LOG.sort();json.dump(LOG,open('suoni.json','w'),ensure_ascii=False);print(len(LOG),'suoni')
