# V4 "Non ci credo" — voice-led mix: synthesized score (120 BPM) + frame-synced sound design (earshot SFX, MIT) + code-made CRACK.
import numpy as np,wave,subprocess,os,sys
SR=48000;DUR=33.2;N=int(SR*DUR);O=os.path.dirname(os.path.abspath(__file__))+'/';X=O+'../amz/sfx/'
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
WA=json.load(open(O+'anchors.json'))
def un(t):
  return float(np.interp(t,[b for a,b in WA],[a for a,b in WA]))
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

# ---------- extra synths ----------
def siren(d,g=1):n=int(d*SR);t=tt(n);f=700+300*np.sin(2*np.pi*1.6*t);x=np.sign(np.sin(2*np.pi*np.cumsum(f)/SR))*.4+np.sin(2*np.pi*np.cumsum(f)/SR)*.6;env=np.minimum(1,t/.05)*np.minimum(1,(d-t)/.2);return lpf(x*env,3500)*g
def heart(g=1):n=int(.5*SR);t=tt(n);a=np.sin(2*np.pi*52*t)*np.exp(-t*18);b=np.sin(2*np.pi*46*np.maximum(0,t-.16))*np.exp(-np.maximum(0,t-.16)*20)*(t>.16)*.75;return (a+b)*g
def glitch(d,g=1):n=int(d*SR);x=rng.standard_normal(n);blk=int(.012*SR);m=np.repeat(rng.random(n//blk+1)>.45,blk)[:n];return hpf(x*m,900)*g
def rewind(d,g=1):n=int(d*SR);t=tt(n);f=2400*np.exp(-t*2)+300;x=np.sin(2*np.pi*np.cumsum(f)/SR)*.3+hpf(rng.standard_normal(n),2000)*.4*np.abs(np.sin(2*np.pi*14*t));return x*np.minimum(1,t/.02)*np.minimum(1,(d-t)/.05)*g
# ---------- SOUND DESIGN BITCOIN x AI (cinematic, every sound has a visible cause, no music) ----------
S(0.0,'whoosh_heavy_1',-12,2600,dur=.35);S(0.04,'coin_soft_1',-16);add(SFX,sub(55,1.0,.4),0.0,db(-16))        # coin spins in, price falling
for k in range(10):S(0.05+k*.07,f'dial_click_{k%3+1}',-27,9000,pan=((k%5)-2)*.15,dur=.06)                      # ticker counting down
S(0.55,'cymbal_reverse',-15,9000,rev=True,dur=.25)
add(SFX,crack(),0.775,db(-6));S(0.78,'boom_heavy',-7,200);S(0.78,'hit_drop_1',-12,2600);S(0.8,'glass_tap_2',-18,9000)   # the coin CRACKS
S(0.9,'coin_soft_2',-18);S(1.05,'coin_soft_3',-20);S(1.3,'whoosh_heavy_2',-14,2400,dur=.25)                     # halves fall, whip up
S(1.5,'whoosh_low_1',-20,2500,dur=.6)                                                                          # chart draws
S(1.95,'thump_appear_1',-16,3000)                                                                             # CAUSA? pin drops
for k in range(12):S(2.6+k*.05,f'keyboard_mechanical_{k%8+1}',-26,9000,pan=((k%5)-2)*.12,dur=.06)             # scramble decode
add(SFX,glitch(.3,.5),2.62,db(-20));S(2.75,'stamp_press_1',-13)                                               # AI
S(3.95,'whoosh_heavy_3',-14,2600,dur=.25)                                                                     # push to alarm
add(SFX,siren(3.0,.6),4.15,db(-22))                                                                           # siren under the alarm
S(4.3,'thump_appear_2',-15,3000)
S(6.02,'stamp_press_2',-9);S(6.02,'boom_heavy',-12,200);S(6.02,'switch_industrial',-17,5000)                   # ALLARME
for k in range(10):S(6.5+k*.045,f'keyboard_laptop_{k%6+1}',-25,9000,dur=.06)                                   # CRITTOGRAFIA decodes
S(7.18,'impact_suck',-15,6000);S(7.2,'hit_drop_2',-16,2600)                                                   # red flash cut
S(7.4,'lock_latch_1',-15)                                                                                     # lock appears
for k in range(16):S(8.6+k*.075,f'typewriter_key_{k%4+1}',-24,9000,pan=((k%5)-2)*.12,dur=.08)                 # private key cracked
S(9.08,'stamp_press_1',-14)                                                                                   # CHIAVI PRIVATE
S(9.8,'lock_latch_3',-9);S(9.82,'boom_heavy',-14,200);S(9.83,'hit_drop_1',-15,2600)                            # lock pops open
S(10.62,'stamp_press_2',-13)
for k in range(14):S(10.6+k*.07,f'coin_soft_{k%3+1}',-20,9000,pan=((k%5)-2)*.2)                                # coins drain
S(10.6,'cash_register_open_1',-19)
add(SFX,rewind(.45,.6),11.9,db(-14));S(11.93,'boom_heavy',-11,200);S(11.95,'stamp_press_1',-12)                # REWIND + MA…
S(12.32,'swell_air',-22,4000,dur=1.4)                                                                         # spotlight
S(13.82,'lock_latch_2',-10);S(13.9,'thump_soft_1',-13)                                                        # lock shuts again
S(15.06,'stamp_press_2',-8);S(15.07,'boom_heavy',-13,200)                                                     # NESSUNA PROVA stamp
S(15.48,'tick_glass_2',-20,9000);S(15.82,'tick_glass_4',-20,9000)                                              # fact lines
for b in [16.55,17.1,17.62,18.12,18.69,19.12,19.52,19.84]:add(SFX,heart(.9),b,db(-9))                          # heartbeat
S(18.69,'stamp_press_1',-12);add(SFX,sub(45,1.0,.5),18.69,db(-14))                                             # PAURA
add(SFX,np.sin(2*np.pi*1000*tt(int(.5*SR)))*np.minimum(1,(.5-tt(int(.5*SR)))/.05)*.25,20.1,db(-26))             # flatline beep
S(20.15,'fall_sub',-15)
add(SFX,glitch(.35,.6),20.55,db(-18));S(20.6,'switch_panel_1',-16)                                             # cut to the code
for k in range(30):S(20.8+k*.08,f'keyboard_laptop_{k%6+1}',-25,9000,pan=((k%5)-2)*.1,dur=.06)                  # code typing
S(22.2,'whoosh_low_2',-24,2500,dur=1.3)                                                                       # render bar
S(23.42,'cymbal_reverse',-15,9000,rev=True,dur=.25)
add(SFX,crack(),23.665,db(-10));S(23.67,'boom_heavy',-9,200);S(23.67,'sparkle_burst',-18,9000)                 # FATTO CON CLAUDE
S(24.3,'whoosh_airy_1',-22,6000,dur=.3)
for k in range(7):S(24.4+k*.05,f'keyboard_laptop_{k%6+1}',-21,9000)                                          # typing BITCOIN
S(24.8,'send_lift',-15);S(24.69,'stamp_press_1',-12);S(24.85,'like_pop_2',-18)
S(25.3,'notify_pair',-12)                                                                                     # DM arrives
S(25.85,'whoosh_stick_1',-22,5000)
sfx=SFX.copy()
# ---------- voice + ducking ----------
w=wave.open(O+'voce_orig48.wav');v=np.frombuffer(w.readframes(w.getnframes()),np.int16).astype(np.float32)/32768;vo=np.zeros(N);vo[:min(N,len(v))]=v[:N]
env=np.sqrt(np.convolve(vo**2,np.ones(960)/960,'same'));env=env/(env.max()+1e-9);act=np.clip((env-.03)/.12,0,1)
k=np.ones(int(.08*SR))/int(.08*SR);act=np.convolve(act,k,'same')
duckS=db(-6.5)**act
def wr(f,a):
  w=wave.open(f,'wb');w.setnchannels(2);w.setsampwidth(2);w.setframerate(SR);w.writeframes((np.clip(a,-1,1)*32767).astype(np.int16).tobytes());w.close()
Vv=np.stack([vo,vo],1)
S2=sfx*duckS[:,None]*1.35
# level check: SFX at least 6 dB under the voice while she speaks
m=act>.5;rv=np.sqrt((Vv[m,0]**2).mean());rs=np.sqrt((S2[m].mean(1)**2).mean());print('voice vs sfx (speech) dB:',round(20*np.log10(rv/rs),1))
rs_all=np.sqrt((S2.mean(1)**2).mean());print('voice(speech) vs sfx(overall) dB:',round(20*np.log10(rv/rs_all),1))
wr(O+'sfx_only.wav',S2);wr(O+'mix_nomusic_raw.wav',np.tanh((Vv+S2)*1.05)/1.05)
subprocess.run(['ffmpeg','-v','error','-y','-i',O+'mix_nomusic_raw.wav','-af','loudnorm=I=-14:TP=-1.0:LRA=11,alimiter=limit=0.89:level=false','-ar','48000','-t',str(DUR),O+'mix_nomusic.wav'],check=True)
print('ok')
