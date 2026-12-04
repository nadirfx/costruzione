# V4 "Non ci credo" — voice-led mix: synthesized score (120 BPM) + frame-synced sound design (earshot SFX, MIT) + code-made CRACK.
import numpy as np,wave,subprocess,os,sys
SR=48000;DUR=21.4;N=int(SR*DUR);O=os.path.dirname(os.path.abspath(__file__))+'/';X=O+'../amz/sfx/'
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

# ---------- SOUND DESIGN SUPERPOWERS — every sound has a visible cause, no music ----------
# 01 HOOK
S(0.0,'whoosh_heavy_1',-12,2600,dur=.3);S(0.06,'stamp_press_1',-14);S(0.06,'thump_soft_1',-15)      # CLAUDE flies in on frame 0
S(1.3,'whoosh_airy_2',-24,5000,dur=.25)                                                              # NEL MODO rises
S(1.5,'cymbal_reverse',-18,9000,rev=True,dur=.3)
S(1.74,'knife_slice_1',-11,9000);add(SFX,crack(),1.735,db(-9));S(1.74,'boom_heavy',-10,220);S(1.75,'hit_drop_1',-14,2600)   # the cut + SBAGLIATO
for k in range(6):S(1.82+k*.06,f'keyboard_mechanical_{k%8+1}',-27,9000,pan=(k-3)*.1,dur=.1)          # /plugin install typed in the gap
S(2.2,'impact_suck',-13,6000,rev=True,dur=.22);S(2.42,'fall_sub',-16)                                # zoom through the gap
# 02 SKILL
S(2.42,'whoosh_airy_3',-20,6000,dur=.3);S(2.5,'paper_card_1',-20)                                    # card flips in
for k in range(5):S(3.0+k*.03,['land_wood_1','tick_wood_2','land_wood_2','tick_wood_4','land_wood_3'][k],-20,7000,pan=(k-2)*.12)   # SKILL letters
S(3.36,'stamp_press_2',-9);S(3.36,'boom_heavy',-12,200);S(3.37,'thump_soft_2',-15)                   # GRATUITA stamp
S(3.92,'whoosh_heavy_2',-13,2400,dur=.35)                                                            # whip up
# 03 GITHUB 332.000
tt_=4.52;k=0
while tt_<5.35:
  S(tt_,f'dial_click_{k%3+1}',-25,9000,pan=((k%5)-2)*.15,dur=.08);k+=1;tt_+=(1/16 if tt_<5.0 else 1/9)
for i in range(7):
  if i!=3:S(4.6+.28+i*.13,'tick_metal_%d'%(i%3+1),-21,9000,pan=(i-3)*.12)                            # each digit locks
S(5.35,'timpani_hit',-16,2000);S(5.35,'hit_drop_2',-14,2600)                                         # ring
S(5.8,'whoosh_stick_2',-20,5000,dur=.2);S(5.86,'thump_appear_1',-16,3000)                            # STELLE SU GITHUB
S(6.1,'click_mouse',-15,9000);S(6.36,'sparkle_burst',-19,9000)                                       # Star button clicked
S(6.36,'rise_reverse',-17,8000,dur=.2)
S(6.56,'boom_heavy',-11,200);S(6.56,'switch_industrial',-16,5000)                                    # orange flood
# 04 TEAM
S(6.72,'thump_appear_2',-16,3000)
for t0,n in [(7.46,4),(7.88,9),(8.31,16)]:
  S(t0,'whoosh_airy_4',-22,6000,dur=.25)
  for j in range(min(n,6)):S(t0+.02+j*.022,f'bubblewrap_pop_{j%8+1}',-24,9000,pan=(j-2.5)*.15)       # tiles split
S(8.72,'whoosh_heavy_3',-15,2600,dur=.2);S(8.78,'stamp_press_1',-10);S(8.78,'boom_heavy',-12,200)   # SENIOR band
S(9.26,'whoosh_heavy_1',-14,2600,pan=-.6,dur=.3)                                                     # push left
# 05 METODO
S(9.45,'paper_card_2',-19);S(9.74,'thump_soft_3',-15)                                                # card + PIANIFICA
for i in range(5):S(9.85+i*.11,f'keyboard_laptop_{i%6+1}',-21,9000,pan=(i-2)*.1)                     # tasks typed
S(10.5,'whoosh_low_1',-21,2000,dur=.4);S(10.94,'stamp_press_2',-14)                                  # DISTRIBUISCE
for i in range(5):S(11.04+i*.16,'whoosh_stick_%d'%(i%3+1),-24,6000,pan=(i-2)*.3,dur=.18);S(11.3+i*.16,f'tap_tone_{i+1}',-24,8000,pan=(i-2)*.3)   # tasks fly to agents
S(12.2,'stamp_press_1',-12);S(12.2,'hit_drop_1',-15,2600)                                            # AGENTI
S(12.66,'stamp_press_2',-14);S(12.66,'whoosh_airy_5',-22,6000)                                       # VERIFICA + scan
for i in range(5):S(12.78+i*.15,f'tick_glass_{i+1}',-20,9000,pan=(i-2)*.3)                           # checks
S(14.0,'thump_soft_1',-14);S(14.0,'success_done_1',-20)                                              # MODIFICA
S(14.5,'switch_industrial',-15,5000)                                                                 # orange flash cut
# 06 TEST
for i in range(14):S(15.0+i*.045,f'keyboard_mechanical_{i%8+1}',-26,9000,pan=((i%5)-2)*.1,dur=.08)   # code typed
S(15.45,'stamp_press_1',-12);S(15.6,'error_fall_1',-18);S(15.75,'error_double',-19)                  # NON SUPERA + fails
S(16.0,'hit_drop_2',-12,2600)
add(SFX,hpf(np.random.default_rng(3).standard_normal(int(.3*SR)),1200)*np.exp(-np.arange(int(.3*SR))/SR*9)*.6,16.0,db(-16))   # glitch burst on TEST
S(16.36,'whoosh_heavy_2',-12,2400,dur=.25);S(16.5,'boom_heavy',-8,200);S(16.5,'lock_latch_1',-11)   # gate slams: NON VA
S(16.82,'stamp_press_2',-9);S(16.82,'timpani_hit',-15,2000)                                          # AVANTI.
S(17.18,'rise_reverse',-17,8000,dur=.2);S(17.3,'impact_suck',-14,6000)                               # white flash
# 07 SUPERPOWERS
S(17.4,'whoosh_airy_6',-22,6000)
S(17.55,'cymbal_reverse',-15,9000,rev=True,dur=.32)
add(SFX,crack(),17.855,db(-9));S(17.86,'boom_heavy',-8,200);S(17.86,'hit_drop_1',-12,2600);S(17.86,'swell_gong',-20,3000)   # SUPER
S(18.08,'stamp_press_1',-10);S(18.08,'thump_soft_2',-14)                                             # POWERS
for i in range(10):S(18.23+i*.045,f'keyboard_laptop_{i%6+1}',-25,9000,dur=.08)                       # install line types
S(18.68,'success_triad_1',-21)
S(18.84,'whoosh_heavy_3',-13,2600,dur=.25)                                                           # whip up to CTA
# 08 CTA
S(19.0,'whoosh_airy_1',-23,6000,dur=.3)
for k in range(5):S(19.06+k*.06,f'keyboard_laptop_{k%6+1}',-21,9000)                                # typing SUPER
S(19.4,'send_lift',-15);S(19.45,'stamp_press_1',-11);S(19.45,'boom_heavy',-15,180);S(19.5,'like_pop_2',-18)   # SUPER posted + slam
S(19.75,'notify_pair',-12)                                                                           # DM arrives
S(20.3,'whoosh_airy_2',-24,6000,dur=.25)
for k in range(5):S(20.3+k*.05,f'tick_glass_{k%6+1}',-25,9000,pan=(k-2)*.2)                          # letters reroll
sfx=SFX.copy()
# ---------- voice + ducking ----------
w=wave.open(O+'voce_48.wav');v=np.frombuffer(w.readframes(w.getnframes()),np.int16).astype(np.float32)/32768;vo=np.zeros(N);vo[:min(N,len(v))]=v[:N]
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
