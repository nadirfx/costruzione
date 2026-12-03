# V2 "Porca miseria" — voice-led mix: synthesized score (120 BPM) + frame-synced sound design (earshot SFX, MIT) + code-made CRACK.
import numpy as np,wave,subprocess,os,sys
SR=48000;DUR=19.5;N=int(SR*DUR);O=os.path.dirname(os.path.abspath(__file__))+'/';X=O+'../amz/sfx/'
rng=np.random.default_rng(11)
def tt(n):return np.arange(n)/SR
def lpf(x,fc):F=np.fft.rfft(x);f=np.fft.rfftfreq(len(x),1/SR);F*=1/(1+(f/fc)**4);return np.fft.irfft(F,n=len(x))
def hpf(x,fc):F=np.fft.rfft(x);f=np.fft.rfftfreq(len(x),1/SR);F*=1-1/(1+(f/fc)**4);return np.fft.irfft(F,n=len(x))
def rd(f):
  w=wave.open(f);a=np.frombuffer(w.readframes(w.getnframes()),np.int16).astype(np.float32)/32768;a=a.reshape(-1,w.getnchannels()).mean(1)
  if w.getframerate()!=SR:a=np.interp(np.arange(0,len(a),w.getframerate()/SR),np.arange(len(a)),a)
  return a
MUS=np.zeros((N,2));SFX=np.zeros((N,2))
def add(B,sig,t0,g=1.0,pan=0.0):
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
  a=a/(np.abs(a).max()+1e-6);add(SFX,a,t-(len(a)/SR if rev else 0),db(g),pan)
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
# ---------- SCORE: dark 120 BPM pulse, enters after the hook, micro-cuts, crescendo in the brand scene ----------
B=.5;notes=[38,38,41,36]
cuts=[(8.28,8.56),(9.97,10.22),(13.96,14.08)]
incut=lambda t:any(a<=t<b for a,b in cuts)
for b in range(int((DUR-1.3)/B)+1):
  t0=1.3+b*B
  if t0>=DUR-.2 or incut(t0):continue
  bar=int((t0-1.3)//2);crescendo=10.9<=t0<14.0
  add(MUS,kick(.9 if t0>=10.9 else .75),t0)
  if t0>=5.3 and not incut(t0+B/2):add(MUS,hat(.16 if crescendo else .11),t0+B/2,pan=.2)
  if crescendo:add(MUS,hat(.07),t0+B/4,pan=-.25);add(MUS,hat(.07),t0+3*B/4,pan=-.25)
  if (b%2==1) and t0>=8.56:add(MUS,clap(.22 if crescendo else .16),t0)
  if not incut(t0):add(MUS,bass(notes[bar%4]-12+12,.45,.42),t0)
for t0,ch,d in [(1.3,[50,53,57],4),(5.3,[48,53,57],3),(8.56,[50,53,57],1.4),(10.22,[46,50,53],.7),(10.9,[50,53,57,62],3.06),(14.08,[50,53,57,60],5.3)]:add(MUS,pad(ch,d,.22),t0)
add(MUS,riser(3.0,.42),10.96);add(MUS,riser(1.0,.3),7.3)
music=MUS.copy()
# ---------- SOUND DESIGN (each sound has a visible cause) ----------
# HOOK
S(0.0,'whoosh_heavy_1',-12,2600,pan=.4,dur=.35);S(0.18,'thump_soft_1',-14)            # PORCA slams in from the right, lands
S(0.64,'cymbal_reverse',-18,9000,rev=True,dur=.9)                                       # reverse swell into the crack
add(SFX,crack(),0.635,db(-7))                                                           # CRACK on MISERIA
S(0.64,'boom_heavy',-8,220);S(0.64,'hit_drop_1',-12,2600)                              # sub-bass impact
S(0.66,'whoosh_low_2',-16,1400,dur=.4)                                                  # MISERIA slams up
S(1.02,'thump_appear_1',-13,3000);add(SFX,sub(55,.4,.5),1.02,db(-10))                  # accent stomp + second punch-in
S(1.3,'impact_suck',-13,6000,rev=True,dur=.26);S(1.3,'fall_sub',-14)                   # punched through the P -> new space
# SOFTWARE
S(1.35,'swell_air',-24,3000,dur=1.4)
S(1.55,'whoosh_airy_2',-22,3000,pan=.2)                                                 # AE floats in from depth
S(2.05,'tap_tone_3',-24)
for k,t0 in enumerate([3.05,3.14,3.22]):S(t0,f'lock_latch_{k+1}',-20,6000,pan=-.1)   # compression: layers clamp
add(SFX,sub(120,.4,.35,40),3.05,db(-12))                                                # pitch-down compression tone
S(3.49,'knife_slice_1',-17,9000,pan=-.2)                                                # strike through "After Effects"
S(3.55,'whoosh_heavy_2',-13,2200,pan=-.7,dur=.45)                                       # fast exit left
S(3.62,'whoosh_rope',-17,4000,pan=.5)                                                   # camera crosses, Higgsfield arrives
S(4.27,'whoosh_stick_2',-17,5000,pan=.3)                                                # 3D rotation
for k in range(12):S(4.75+k*.045,f'tick_glass_{k%6+1}',-24-(k%3)*2,9000,pan=(rnd:=((k*37)%11)/5.5-1))  # controlled slice dissolve: digital texture
S(4.95,'knife_slice_1',-18,9000,pan=.2)
# TIMELINE
for r in range(7):S(5.3+r*.07,f'tick_wood_{r%6+1}',-21,7000,pan=(r-3)*.12)            # layers snap in
for k in range(14):S(5.5+k*.1,f'tap_tone_{k%8+1}',-29,8000,pan=((k%5)-2)*.2)          # keyframes appear
S(5.6,'clock_mechanical_1',-27,6000,dur=1.6)                                            # playhead scrubbing
S(7.36,'impact_suck',-12,5000);S(7.4,'rise_reverse',-20,8000,dur=.33)                  # everything sucked to one point
S(7.72,'stamp_press_1',-12);S(7.72,'hit_drop_2',-13,2400);S(7.74,'switch_industrial',-20,5000)   # ZERO KEYFRAME (mechanical/digital peak)
# PROMPT
S(8.3,'swell_air',-20,5000,dur=.5)                                                      # white iris
chars=86;tt0,tt1=8.62,9.86
for k in range(0,chars,2):S(tt0+(tt1-tt0)*k/chars,f'keyboard_mechanical_{k%8+1}',-27,9000,pan=((k%7)-3)*.06,dur=.12)
S(9.99,'switch_panel_1',-14);S(9.99,'thump_soft_2',-15)                                 # enter
for k in range(6):S(10.05+k*.06,f'whoosh_airy_{k%6+1}',-24,7000,pan=((k%3)-1)*.5,dur=.3)  # characters lift off
S(10.42,'stamp_press_2',-15)                                                            # ANIMAZIONE assembles
# BRAND — one slam per word, a cut on every chromatic inversion
S(10.91,'whoosh_heavy_1',-15,2600,pan=-.5,dur=.25);S(10.97,'stamp_press_1',-13);S(10.97,'thump_soft_1',-15)          # ORA (from the left)
S(11.17,'whoosh_low_2',-18,1500,dur=.2);S(11.19,'stamp_press_2',-14);add(SFX,sub(60,.35,.45),11.19,db(-12))        # IMMAGINA (from below)
S(11.72,'switch_panel_2',-15);S(11.74,'hit_drop_2',-14,2600)                                                         # inversion to white
S(11.75,'stamp_press_1',-15);S(11.93,'whoosh_stick_3',-20,5000,dur=.2);S(11.95,'stamp_press_2',-15)                  # COSA / POTRESTI
S(12.53,'whoosh_heavy_3',-17,2600,pan=.5,dur=.22);S(12.55,'stamp_press_1',-13);S(12.55,'thump_appear_2',-16)         # CREARE
for k in range(4):S(12.62+k*.08,f'tick_metal_{k%3+1}',-24,8000,pan=-.4+k*.25)                                          # micro list ticks in
S(12.95,'cymbal_reverse',-19,9000,rev=True,dur=.28)
S(13.2,'switch_industrial',-17,5000);S(13.23,'boom_heavy',-11,200);S(13.23,'stamp_press_2',-12);S(13.23,'hit_drop_1',-13,2600)  # inversion to orange + BRAND.
S(13.74,'impact_suck',-13,6000,rev=True,dur=.26)                                                                        # punched through the full stop
S(13.96,'cymbal_reverse',-18,9000,rev=True,dur=.6)
# CTA
S(14.02,'hit_drop_1',-14,2600)
S(14.59,'stamp_press_1',-11);S(14.59,'boom_heavy',-14,180)                             # MOTION slams
for k in range(6):S(14.62+k*.06,f'keyboard_laptop_{k%6+1}',-21,9000)                   # typing MOTION
S(15.15,'send_lift',-15);S(15.22,'like_pop_2',-18)                                      # send + comment posted
S(15.88,'notify_pair',-12)                                                              # automatic DM arrives
S(16.3,'whoosh_stick_1',-21,5000)
S(18.9,'tick_glass_2',-26)
sfx=SFX.copy()
# ---------- voice + ducking ----------
w=wave.open(O+'voce_48.wav');v=np.frombuffer(w.readframes(w.getnframes()),np.int16).astype(np.float32)/32768;vo=np.zeros(N);vo[:min(N,len(v))]=v[:N]
env=np.sqrt(np.convolve(vo**2,np.ones(960)/960,'same'));env=env/(env.max()+1e-9);act=np.clip((env-.03)/.12,0,1)
k=np.ones(int(.08*SR))/int(.08*SR);act=np.convolve(act,k,'same')
duckM=db(-9)**act;duckS=db(-4)**act
def wr(f,a):
  w=wave.open(f,'wb');w.setnchannels(2);w.setsampwidth(2);w.setframerate(SR);w.writeframes((np.clip(a,-1,1)*32767).astype(np.int16).tobytes());w.close()
V=np.stack([vo,vo],1)*1.0
full=V+music*duckM[:,None]*.55+sfx*duckS[:,None]*1.5
nomus=V+sfx*duckS[:,None]*1.5
for nm,a in [('mix_full_raw.wav',full),('mix_nomusic_raw.wav',nomus)]:wr(O+nm,np.tanh(a*1.05)/1.05)
for src,dst in [('mix_full_raw.wav','mix_full.wav'),('mix_nomusic_raw.wav','mix_nomusic.wav')]:
  subprocess.run(['ffmpeg','-v','error','-y','-i',O+src,'-af','loudnorm=I=-14:TP=-1.0:LRA=11,alimiter=limit=0.89:level=false','-ar','48000','-t',str(DUR),O+dst],check=True)
print('ok')
