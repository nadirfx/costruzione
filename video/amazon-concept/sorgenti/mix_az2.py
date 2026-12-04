# V4 "Non ci credo" — voice-led mix: synthesized score (120 BPM) + frame-synced sound design (earshot SFX, MIT) + code-made CRACK.
import numpy as np,wave,subprocess,os,sys
SR=48000;DUR=21.0;N=int(SR*DUR);O=os.path.dirname(os.path.abspath(__file__))+'/';X=O+'../amz/sfx/'
rng=np.random.default_rng(11)
def tt(n):return np.arange(n)/SR
def lpf(x,fc):F=np.fft.rfft(x);f=np.fft.rfftfreq(len(x),1/SR);F*=1/(1+(f/fc)**4);return np.fft.irfft(F,n=len(x))
def hpf(x,fc):F=np.fft.rfft(x);f=np.fft.rfftfreq(len(x),1/SR);F*=1-1/(1+(f/fc)**4);return np.fft.irfft(F,n=len(x))
def rd(f):
  w=wave.open(f);a=np.frombuffer(w.readframes(w.getnframes()),np.int16).astype(np.float32)/32768;a=a.reshape(-1,w.getnchannels()).mean(1)
  if w.getframerate()!=SR:a=np.interp(np.arange(0,len(a),w.getframerate()/SR),np.arange(len(a)),a)
  return a
MUS=np.zeros((N,2));SFX=np.zeros((N,2))
import json
def un(t):return t
def add(B,sig,t0,g=1.0,pan=0.0,raw=False):
  if not raw:t0=un(t0)
  i=int(round(t0*SR))
  if i<0:sig=sig[-i:];i=0
  if i>=N:return
  s=sig[:N-i];B[i:i+len(s),0]+=s*g*(1-max(0,pan));B[i:i+len(s),1]+=s*g*(1+min(0,pan))
db=lambda d:10**(d/20)
def S(t,name,g=-14,lp=None,hp=None,pan=0,dur=None,rev=False,rate=1.0):
  f=X+name+'.wav'
  if not os.path.exists(f):print('missing',name);return
  a=rd(f)
  if rate!=1.0:a=np.interp(np.arange(0,len(a),rate),np.arange(len(a)),a)
  if dur:a=a[:int(dur*SR)]*np.minimum(1,(int(dur*SR)-np.arange(min(len(a),int(dur*SR))))/(SR*.01))
  if rev:a=a[::-1]
  if lp:a=lpf(a,lp)
  if hp:a=hpf(a,hp)
  a=a/(np.abs(a).max()+1e-6);add(SFX,a,un(t)-(len(a)/SR if rev else 0),db(g),pan,raw=True)
hz=lambda m:440*2**((m-69)/12)
# ---------- synth voices ----------
def kick(g=1):n=int(.42*SR);t=tt(n);f=46+110*np.exp(-t*38);return np.sin(2*np.pi*np.cumsum(f)/SR)*np.exp(-t*7.5)*g
def hat(g=1):n=int(.05*SR);t=tt(n);return hpf(rng.standard_normal(n),8000)*np.exp(-t*90)*g
def clap(g=1):n=int(.22*SR);t=tt(n);x=hpf(rng.standard_normal(n),1300)*(np.exp(-t*32)+.6*np.exp(-np.maximum(0,t-.012)*30)*(t>.012));return lpf(x,7000)*g
def bass(m,d,g=1):n=int(d*SR);t=tt(n);ph=2*np.pi*hz(m)*t;x=(np.sin(ph)+.35*np.sin(2*ph)+.15*np.sign(np.sin(ph)))*np.minimum(1,t/.01)*np.exp(-t*3);return lpf(x,900)*g
def pad(ms,d,g=1):n=int(d*SR);t=tt(n);x=sum(np.sin(2*np.pi*hz(m)*t+.4*np.sin(2*np.pi*.25*t))+.25*np.sin(2*np.pi*hz(m)*2.004*t) for m in ms);env=np.minimum(1,t/.5)*np.minimum(1,(d-t)/.6);return lpf(x*env,1600)*g/len(ms)
def riser(d,g=1):n=int(d*SR);t=tt(n);u=t/d;x=hpf(rng.standard_normal(n),900)*u**2.4;s=np.sin(2*np.pi*np.cumsum(150+2200*u**2)/SR)*u**3*.35;return (lpf(x,9000)+s)*g
def sub(f0,d,g=1,f1=None):n=int(d*SR);t=tt(n);f=f0 if f1 is None else f0+(f1-f0)*t/d;return np.sin(2*np.pi*np.cumsum(np.full(n,1.0)*f)/SR)*np.minimum(1,t/.004)*np.exp(-t*2.2)*g
# ---------- CRACK (code-made): transient + fracture crackles + sub drop + air tail ----------
def crack():
  n=int(1.6*SR);t=tt(n);x=np.zeros(n)
  tr=hpf(rng.standard_normal(int(.012*SR)),1500)*np.exp(-tt(int(.012*SR))*260);x[:len(tr)]+=tr*1.6
  for k,dt in enumerate([.0,.004,.009,.017,.026,.041,.058]):
    i=int(dt*SR);m=int(.006*SR);x[i:i+m]+=hpf(rng.standard_normal(m),2500)*np.exp(-tt(m)*600)*(1.2-k*.13)
  body=lpf(rng.standard_normal(n),3200)*np.exp(-t*22)*.7;x+=body
  f=38+80*np.exp(-t*9);x+=np.sin(2*np.pi*np.cumsum(f)/SR)*np.exp(-t*2.6)*1.3
  x+=hpf(rng.standard_normal(n),5000)*np.exp(-t*5)*.08
  return np.tanh(x*1.4)

# ---------- SOUND DESIGN AMAZON 2D (elegant, every sound has a visible cause, no music) ----------
S(0.0,'swell_air',-20,5000,dur=1.6);S(0.02,'tap_tone_2',-22,8000)
for k in range(3):S(0.45+k*.45,'tap_tone_%d'%(k+3),-28,8000,pan=(k-1)*.3)             # ripples
S(1.06,'like_pop_1',-17)                                                               # desire pulse
S(1.9,'whoosh_airy_1',-19,6000,dur=.45)                                                # dot stretches into the search bar
for k in range(11):S(2.28+k*.055,f'keyboard_laptop_{k%6+1}',-23,9000,dur=.08)          # typing
S(3.3,'click_trackpad_1',-14);S(3.36,'whoosh_low_1',-21,2500,dur=.4)
for i in range(4):S(3.52+i*.07,f'tap_tone_{i+4}',-23,8000,pan=(i%2-.5)*.6)             # cards cascade
S(4.32,'like_pop_2',-14);add(SFX,sub(65,.4,.35),4.32,db(-19))                          # heart
S(5.0,'whoosh_low_2',-17,2500,dur=.6);S(5.15,'whoosh_rope',-26,4000,dur=1.5);S(5.66,'swell_gong',-24,4000,dur=1.2)   # wall
S(6.9,'whoosh_airy_3',-19,6000,dur=.35);S(7.0,'thump_appear_2',-17,3000)
S(7.46,'click_trackpad_1',-11);S(7.5,'whoosh_heavy_1',-17,2600,dur=.45);S(7.52,'boom_heavy',-20,200);S(7.62,'success_done_1',-19)
S(8.42,'pencil_write_1',-21,dur=.6)                                                    # box drawn
S(9.02,'paper_card_2',-16);S(9.19,'paper_card_3',-16);S(9.35,'tape_roll_1',-15,dur=.4)
S(9.95,'whoosh_airy_4',-20,6000,dur=.3);S(10.22,'whoosh_low_3',-20,2500,dur=.4)
S(10.35,'whoosh_rope',-25,4000,dur=.6);S(10.6,'thump_appear_1',-16,3000);S(10.5,'whoosh_airy_5',-21,6000,dur=.9)
S(11.42,'land_soft',-12);S(11.5,'notify_pop_1',-19)                                    # arrives home
S(12.15,'whoosh_stick_1',-22,6000,dur=.25)
for i in range(4):S(12.35+.25*i,f'tick_glass_{i+1}',-18,9000,pan=(i-1.5)*.25)           # tracker steps
S(13.12,'success_fifth',-21)
S(13.42,'whoosh_low_1',-19,2500,dur=.4)
for k in range(10):S(13.5+k*.07,f'bubblewrap_pop_{k%8+1}',-28,9000,pan=((k%5)-2)*.2)    # plus signs bloom
S(14.92,'whoosh_airy_2',-21,6000);S(15.0,'whoosh_rope',-26,4000,dur=1.4)
add(SFX,riser(1.35,.32),16.62);S(17.6,'whoosh_heavy_2',-15,2400,dur=.4);S(17.95,'impact_suck',-19,6000,dur=.3)
S(18.38,'swell_air',-21,4000,dur=1.4);S(18.6,'whoosh_stick_2',-23,6000,dur=.3);S(19.2,'tick_glass_2',-18,9000);S(19.22,'success_fifth',-23)
sfx=SFX.copy()
# ---------- voice + ducking ----------
w=wave.open(O+'voce_48.wav');v=np.frombuffer(w.readframes(w.getnframes()),np.int16).astype(np.float32)/32768;vo=np.zeros(N);vo[:min(N,len(v))]=v[:N]
env=np.sqrt(np.convolve(vo**2,np.ones(960)/960,'same'));env=env/(env.max()+1e-9);act=np.clip((env-.03)/.12,0,1)
k=np.ones(int(.08*SR))/int(.08*SR);act=np.convolve(act,k,'same')
duckS=db(-6.5)**act
def wr(f,a):
  w=wave.open(f,'wb');w.setnchannels(2);w.setsampwidth(2);w.setframerate(SR);w.writeframes((np.clip(a,-1,1)*32767).astype(np.int16).tobytes());w.close()
Vv=np.stack([vo,vo],1)
S2=sfx*duckS[:,None]*2.15
# level check: SFX at least 6 dB under the voice while she speaks
m=act>.5;rv=np.sqrt((Vv[m,0]**2).mean());rs=np.sqrt((S2[m].mean(1)**2).mean());print('voice vs sfx (speech) dB:',round(20*np.log10(rv/rs),1))
rs_all=np.sqrt((S2.mean(1)**2).mean());print('voice(speech) vs sfx(overall) dB:',round(20*np.log10(rv/rs_all),1))
wr(O+'sfx_only.wav',S2);wr(O+'mix_nomusic_raw.wav',np.tanh((Vv+S2)*1.05)/1.05)
subprocess.run(['ffmpeg','-v','error','-y','-i',O+'mix_nomusic_raw.wav','-af','loudnorm=I=-14:TP=-1.0:LRA=11,alimiter=limit=0.89:level=false','-ar','48000','-t',str(DUR),O+'mix_nomusic.wav'],check=True)
print('ok')
