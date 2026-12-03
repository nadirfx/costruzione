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
WA=json.load(open(O+'anchors.json'))
def un(t):
  return float(np.interp(t,[b for a,b in WA],[a for a,b in WA]))   # animation time -> new voice time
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

# ---------- SOUND DESIGN — every sound has a visible cause, no music ----------
# 01 HOOK
S(0.0,'whoosh_heavy_1',-12,2600,dur=.3)                                   # NON zooms in on frame 0
S(0.13,'stamp_press_1',-14);S(0.13,'thump_soft_1',-15)                    # NON lands
S(0.20,'whoosh_stick_2',-18,5000,pan=.6,dur=.2);S(0.30,'tick_wood_1',-18,pan=.3)   # CI slides in from the right
S(0.51,'cymbal_reverse',-18,9000,rev=True,dur=.45)
add(SFX,crack(),0.505,db(-7))                                             # CRACK on CREDO
S(0.51,'boom_heavy',-8,220);S(0.51,'hit_drop_1',-12,2600);S(0.52,'switch_industrial',-19,5000)   # impact + orange flood
S(0.93,'rise_reverse',-18,8000,dur=.24)
S(1.17,'impact_suck',-13,6000,rev=True,dur=.26);S(1.17,'fall_sub',-15)   # punched through the C
# 02 PROMPT
S(1.2,'swell_air',-22,3000,dur=1.2);S(1.2,'whoosh_airy_2',-22,3000,pan=.2)          # card arrives
for t0 in [1.12,1.53,2.24]:S(t0,'whoosh_airy_1',-27,5000,pan=-.3,dur=.25)           # headings rise
for k in range(0,29,1):S(1.42+(2.6-1.42)*k/29,f'keyboard_mechanical_{k%8+1}',-27,9000,pan=((k%7)-3)*.06,dur=.12)
S(2.94,'switch_panel_1',-14);S(2.94,'thump_soft_2',-16)                              # send
for k in range(6):S(2.98+k*.08,f'whoosh_airy_{k%6+1}',-24,7000,pan=((k%3)-1)*.5,dur=.3)  # characters lift off
S(3.5,'whoosh_rope',-20,4000);add(SFX,riser(un(4.38)-un(3.2),.42),3.2);add(SFX,sub(60,1.2,.35,170),3.2,db(-14))   # vortex charges
S(4.38,'cymbal_reverse',-17,9000,rev=True,dur=.7)
S(4.38,'boom_heavy',-8,200);S(4.38,'stamp_press_2',-11);S(4.38,'hit_drop_2',-12,2600);S(4.39,'switch_panel_2',-16)   # COSÌ.
S(4.45,'whoosh_low_1',-22,2000,dur=.6)                                                # marquee rows start
S(5.1,'whoosh_heavy_2',-13,2400,dur=.4)                                              # whip up
# 03 DEMO
for k in range(10):S(5.38+.035*k,['land_wood_1','tick_wood_2','land_wood_2','tick_wood_4','land_wood_3'][k%5],-20,7000,pan=(k-4.5)*.1)   # letters land
for k in range(8):S(5.95+.04*k,f'tick_glass_{k%6+1}',-23,9000,pan=(k-3.5)*.12)       # CINETICA flips
S(6.93,'whoosh_airy_3',-16,6000,dur=.35);S(6.99,'thump_appear_1',-16,3000)          # iris
S(7.29,'whoosh_stick_1',-18,6000,pan=-.5,dur=.2);S(7.35,'whoosh_stick_3',-18,6000,pan=.5,dur=.2);S(7.42,'switch_panel_2',-19)  # slats
S(7.62,'knife_slice_1',-15,9000,pan=-.3);S(7.64,'whoosh_heavy_3',-17,2600,pan=.4,dur=.25)   # diagonal wipe
S(8.05,'stamp_press_1',-13);S(8.05,'thump_soft_3',-16)                              # RITMO
S(8.22,'whoosh_airy_4',-24,6000)
S(9.28,'rise_reverse',-20,8000,dur=.3);S(9.52,'sparkle_burst',-21,9000)             # bars collapse into points
# 04 SPHERE
S(9.6,'swell_air',-18,4000,dur=1.6);S(9.6,'whoosh_airy_5',-19,6000)                 # particles converge
S(9.74,'whoosh_rope',-21,4000,pan=-.4)                                              # ring appears
S(10.53,'hit_drop_2',-16,2600);S(10.53,'sparkle_burst_1',-20,9000);add(SFX,sub(70,.5,.35),10.53,db(-14))   # CLAUDE pulse
S(11.16,'impact_suck',-11,6000);S(11.2,'rise_reverse',-18,8000,dur=.25)             # implosion
S(11.45,'boom_heavy',-9,200);S(11.45,'switch_industrial',-16,5000);S(11.46,'stamp_press_1',-15)   # orange flood + shockwave
# 05 ZERO — slot-machine scramble, decelerating, then the 0 lands
tt_=11.5;k=0
while tt_<12.5:
  S(tt_,f'dial_click_{k%3+1}',-25,9000,pan=((k%5)-2)*.15,dur=.08);k+=1;tt_+=(1/15 if tt_<12.0 else 1/10 if tt_<12.3 else 1/6)
S(12.55,'stamp_press_2',-10);S(12.55,'boom_heavy',-10,180);S(12.55,'timpani_hit',-17,2000);S(12.55,'hit_drop_1',-13,2600)
S(13.0,'rise_reverse',-18,8000,dur=.23);S(13.23,'impact_suck',-13,6000,rev=True,dur=.26);S(13.23,'fall_sub',-16)
# 06 DOPPIO
S(13.3,'whoosh_airy_6',-22,6000)
for k in range(9):S(13.72+k*.24,'click_mouse',-21,9000,pan=-.25)                    # keyframes placed by hand
S(13.6,'clock_mechanical_2',-28,6000,dur=2.0)                                        # time passing on the manual lane
S(13.78,'whoosh_low_3',-20,3000,dur=.5);S(14.3,'success_done_1',-19)                # one prompt: done
S(14.63,'tick_glass_3',-25,9000)
S(15.58,'whoosh_stick_2',-20,5000,dur=.2)
S(15.78,'boom_heavy',-8,200);S(15.78,'stamp_press_1',-10);S(15.78,'hit_drop_2',-12,2600);S(15.79,'switch_industrial',-17,5000)   # X2
S(16.3,'whoosh_heavy_1',-13,2600,pan=-.6,dur=.3)                                     # push into the CTA
# 07 CTA
S(16.52,'hit_drop_1',-15,2600)
S(16.95,'stamp_press_1',-11);S(16.95,'boom_heavy',-14,180)                           # TESTO slams
for k in range(5):S(17.05+k*.07,f'keyboard_laptop_{k%6+1}',-21,9000)                 # typing TESTO
S(17.55,'send_lift',-15);S(17.62,'like_pop_2',-18)                                   # send + posted
S(17.75,'notify_pair',-12)                                                           # automatic DM arrives
S(18.28,'whoosh_stick_1',-21,5000)
S(18.9,'whoosh_airy_1',-26,6000,dur=.3)
for k in range(5):S(19.3+k*.05,f'tick_glass_{k%6+1}',-25,9000,pan=(k-2)*.2)          # letters reroll to orange
S(20.2,'tick_glass_2',-28)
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
