# Amazon Prime "Beyond the Box" audio: original 120 BPM electronic score made in code + frame-synced SFX (earshot, MIT).
import numpy as np,wave,subprocess,os
SR=48000;DUR=25.0;N=int(SR*DUR);O=os.path.dirname(os.path.abspath(__file__))+'/';X=O+'sfx/'
rng=np.random.default_rng(7);BEAT=.5
def tt(n):return np.arange(n)/SR
def lp(x,fc):  # one-pole lowpass (vectorised via cumulative filter on chunks)
  a=np.exp(-2*np.pi*fc/SR);y=np.empty_like(x);acc=0.0
  for i in range(len(x)):acc=a*acc+(1-a)*x[i];y[i]=acc
  return y
def lpf(x,fc):
  F=np.fft.rfft(x);f=np.fft.rfftfreq(len(x),1/SR);F*=1/(1+(f/fc)**4);return np.fft.irfft(F,n=len(x))
def hpf(x,fc):
  F=np.fft.rfft(x);f=np.fft.rfftfreq(len(x),1/SR);F*=1-1/(1+(f/fc)**4);return np.fft.irfft(F,n=len(x))
M=np.zeros((N,2))
def add(sig,t0,g=1.0,pan=0.0):
  i=int(t0*SR);
  if i>=N:return
  s=sig[:N-i];M[i:i+len(s),0]+=s*g*(1-max(0,pan));M[i:i+len(s),1]+=s*g*(1+min(0,pan))
hz=lambda m:440*2**((m-69)/12)
def kick(g=1):n=int(.45*SR);t=tt(n);f=48+90*np.exp(-t*35);ph=2*np.pi*np.cumsum(f)/SR;return np.sin(ph)*np.exp(-t*7)*g
def hat(g=1):n=int(.06*SR);t=tt(n);return hpf(rng.standard_normal(n),7000)*np.exp(-t*70)*g
def clap(g=1):n=int(.25*SR);t=tt(n);x=hpf(rng.standard_normal(n),1200)*(np.exp(-t*30)+.5*np.exp(-np.maximum(0,t-.012)*30)*(t>.012));return lpf(x,6000)*g
def pluck(m,d=.35,g=1,bright=3000):n=int(d*SR);t=tt(n);f=hz(m);x=sum(np.sin(2*np.pi*f*k*t)/k for k in range(1,7))*np.exp(-t*7);return lpf(x,bright)*g
def pad(ms,d,g=1):n=int(d*SR);t=tt(n);x=sum(np.sin(2*np.pi*hz(m)*t+np.sin(2*np.pi*.3*t)*.4)+.3*np.sin(2*np.pi*hz(m)*2.003*t) for m in ms);env=np.minimum(1,t/.8)*np.minimum(1,(d-t)/1.2);return lpf(x*env,1800)*g/len(ms)
def sub(m,d,g=1):n=int(d*SR);t=tt(n);env=np.minimum(1,t/.02)*np.exp(-t*1.2);return np.sin(2*np.pi*hz(m)*t)*env*g
def riser(d,g=1):n=int(d*SR);t=tt(n);x=hpf(rng.standard_normal(n),800)*(t/d)**2.2;s=np.sin(2*np.pi*np.cumsum(200+1800*(t/d)**2)/SR)*(t/d)**3*.3;return (lpf(x,2000+9000*0.5)+s)*g
def boom(g=1,f0=55):n=int(2.2*SR);t=tt(n);f=f0+60*np.exp(-t*12);return (np.sin(2*np.pi*np.cumsum(f)/SR)*np.exp(-t*2.2)+lpf(rng.standard_normal(n),400)*np.exp(-t*9)*.6)*g
def chime(m,g=1,d=2.2):n=int(d*SR);t=tt(n);f=hz(m);x=(np.sin(2*np.pi*f*t)+.35*np.sin(2*np.pi*f*2.76*t)*np.exp(-t*3)+.2*np.sin(2*np.pi*f*5.4*t)*np.exp(-t*6))*np.exp(-t*1.6)*np.minimum(1,t/.004);return x*g
# ---------- score (D minor -> resolves to D major colour at the signature) ----------
D2,F2,A2,C3=38,41,45,48
# 0-4 anticipation: sub drone + tension, deep hit on BOX
n=int(4.2*SR);t=tt(n);add(np.sin(2*np.pi*hz(26)*t)*np.minimum(1,t/1.2)*np.minimum(1,(4.2-t)/.5)*.55,0)
add(lpf(rng.standard_normal(n),300)*np.minimum(1,t/2)*.06,0)
add(riser(2.4,.25),.2);add(boom(1.1,48),2.55);add(sub(26,2.5,.7),2.55)
add(riser(.7,.35),3.0)
# 4-9 elegant rhythm
for b in range(int((9-4)/BEAT)):
  tb=4+b*BEAT
  add(kick(.55 if b%2==0 else .4),tb)
  if tb>=5:add(hat(.18),tb+BEAT/2,pan=.2)
arp=[D2+24,F2+24,A2+24,C3+24,A2+24,F2+24]
for i in range(int((9-4)/(BEAT/2))):add(pluck(arp[i%6],.3,.18,2600),4+i*BEAT/2,pan=(-.3 if i%2 else .3))
add(pad([62,65,69],5.2,.22),4.0)
for i,b in enumerate([0,1,2,3,4,5,6,7,8,9]):add(sub(D2-12 if i%4<2 else F2-12,.48,.45),4+b*BEAT)
add(riser(1.2,.45),7.8)
# 9-14 speed: driving pulses, WOW drop, speed ramp, portal
for b in range(int((14-9)/(BEAT/2))):
  tb=9+b*BEAT/2
  if 11.4<=tb<12.4:continue
  if b%2==0:add(kick(.7),tb)
  add(hat(.22 if b%2 else .12),tb+BEAT/4,pan=-.2)
  add(sub([D2,D2,F2,C3-12][(b//4)%4]-12,.22,.5),tb)
add(clap(.35),10.0);add(clap(.35),10.5);add(clap(.4),11.0)
add(boom(1.3,44),11.4);add(sub(26,2.2,.8),11.4);add(pad([62,65,69,72],1.1,.18),11.4)
add(riser(1.5,.6),12.45)
add(boom(.7,60),14.0)
# 14-16.5 reduction
add(pad([62,65,69],2.6,.2),14.0)
# 16.5-21 crescendo with product accents
for b in range(int((21-16.5)/BEAT)):
  tb=16.5+b*BEAT;add(kick(.6),tb);add(hat(.18),tb+BEAT/2,pan=.25)
  if b%2==1:add(clap(.25),tb)
  add(sub([D2,F2,A2-12,C3-12][(b//2)%4]-12,.45,.45),tb)
for i,t0 in enumerate([16.55,16.85,17.15,17.45,17.75]):add(pluck([74,77,81,84,86][i],.6,.32,5000),t0,pan=[-.4,.4,-.3,.3,0][i])
add(pad([62,65,69,74],4.5,.25),16.5);add(riser(1.0,.3),17.6)
# 21-25 resolution + sonic signature
add(pad([62,66,69,73,76],4.2,.26),21.0)
for m,t0,g in [(74,22.0,.5),(81,22.25,.42),(85,22.5,.38),(86,23.05,.32)]:add(chime(m,g),t0)
add(sub(26,2.5,.45),22.0)
music=M.copy();M[:]=0
# ---------- sound effects ----------
import wave as _w
def rd(f):
  w=_w.open(f);a=np.frombuffer(w.readframes(w.getnframes()),np.int16).astype(np.float32)/32768;a=a.reshape(-1,w.getnchannels()).mean(1);return a
def S(t,name,g=-12,lpc=None,pan=0,dur=None):
  if not os.path.exists(X+name+'.wav'):print('missing',name);return
  a=rd(X+name+'.wav');
  if dur:a=a[:int(dur*SR)]
  if lpc:a=lpf(a,lpc)
  a=a/(np.abs(a).max()+1e-6)*10**(g/20);add(a,t,1,pan)
S(.05,'whoosh_low_1',-22,900);S(1.35,'whoosh_airy_1',-24,3000);S(1.4,'tick_metal_1',-26);S(2.3,'tick_metal_2',-26)
S(2.52,'hit_drop_1',-12,2600);S(3.38,'whoosh_heavy_1',-16,1200);S(3.45,'cymbal_reverse',-22,6000,dur=1.2)
S(4.6,'whoosh_low_2',-20,800);S(5.2,'tap_tone_3',-24);S(6.4,'tap_tone_4',-24);S(6.72,'hit_drop_2',-14,2400)
S(5.6,'whoosh_rope_1' if os.path.exists(X+'whoosh_rope_1.wav') else 'whoosh_airy_2',-20,4000,-.3)
S(7.8,'whoosh_heavy_2',-17,1400);S(8.6,'whoosh_heavy_3',-16,1200,.2)
for k,t0 in enumerate([9.4,9.9,10.4,10.9,12.6,12.9,13.2,13.45]):S(t0,f'whoosh_airy_{k%6+1}',-22,5000,(-1)**k*.5)
S(10.15,'tap_tone_2',-22);S(11.38,'hit_drop_1',-11,2600);S(13.55,'whoosh_heavy_1',-14,1500);S(13.9,'cymbal_reverse',-24,6000,dur=.6)
S(14.0,'thump_soft_1',-18);S(14.38,'knife_slice_1',-15,9000);S(14.45,'tape_roll_1',-17,9000,dur=.9)
for k,t0 in enumerate([15.35,15.5,15.8,16.1]):S(t0,f'paper_card_{k%3+1}',-18,7000,(-1)**k*.3)
S(15.45,'cards',-22,6000);S(15.55,'rise_reverse',-22,7000)
for k,t0 in enumerate([16.55,16.85,17.15,17.45,17.75]):S(t0,f'whoosh_stick_{k%2+1}',-23,5000,[-.4,.4,-.3,.3,0][k]);S(t0+.05,'sparkle_burst',-27,9000)
S(18.5,'tap_tone_5',-24);S(18.82,'hit_drop_2',-16,2400)
S(19.9,'whoosh_rope_1' if os.path.exists(X+'whoosh_rope_1.wav') else 'whoosh_airy_3',-21,4000,.3);S(20.9,'whoosh_low_1',-20,700);S(21.25,'whoosh_airy_4',-24,4000)
S(21.95,'tick_glass_1',-22);S(23.0,'tap_tone_1',-26)
sfx=M.copy()
def wr(f,a):
  w=wave.open(f,'wb');w.setnchannels(2);w.setsampwidth(2);w.setframerate(SR);w.writeframes((np.clip(a,-1,1)*32767).astype(np.int16).tobytes());w.close()
mx=music*.9+sfx
mx=np.tanh(mx*1.1)/1.1
wr(O+'mix_raw.wav',mx);wr(O+'sfx_only_raw.wav',sfx)
for src,dst in [('mix_raw.wav','mix.wav'),('sfx_only_raw.wav','sfx_only.wav')]:
  subprocess.run(['ffmpeg','-v','error','-y','-i',O+src,'-af','loudnorm=I=-14:TP=-1.0:LRA=11,alimiter=limit=0.89:level=false','-ar','48000','-t','25',O+dst],check=True)
print('ok')
