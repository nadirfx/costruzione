# Spot sound design (earshot + Openverse/Wikimedia real recordings when available): every sound tied to a visible event, made with earshot (MIT, rendered in code).
# Rules: no music, effects >=6 dB under the voice, camera moves = LOW air only (low-passed), riser ends on the hit,
# flash = shutter, pieces locking = latch/clicks, counting = tick roll. No long high whooshes, no micro-bursts.
import subprocess,numpy as np,wave,math
O='/tmp/claude-0/-home-user-costruzione/f8f5e66a-bca6-52b8-a8d5-01ec917fceb6/scratchpad/spot/';X='/tmp/claude-0/-home-user-costruzione/f8f5e66a-bca6-52b8-a8d5-01ec917fceb6/scratchpad/spot/sfx/'
DUR=16.0;SR=48000;N=int(DUR*SR)
def rd(f):
  w=wave.open(f);a=np.frombuffer(w.readframes(w.getnframes()),np.int16).astype(np.float32)/32768;return a.reshape(-1,w.getnchannels()),w.getframerate()
INFO={};cache={}
def src(n):
  if n not in INFO:
    a,sr=rd(X+n+'.wav');m=a.mean(1);env=np.convolve(np.abs(m),np.ones(240)/240,'same');INFO[n]=(env.argmax()/sr,len(m)/sr,float(np.abs(a).max())+1e-6);cache[n]=a
  return INFO[n]
def lowpass(seg,fc):
  F=np.fft.rfft(seg,axis=0);fr=np.fft.rfftfreq(len(seg),1/SR);F*=(1/(1+(fr/fc)**4))[:,None];return np.fft.irfft(F,n=len(seg),axis=0).astype(np.float32)
E=[]
def A(t,n,g,l=.5,pre=.05,lp=None,pan=0.0):E.append((t,n,g,l,pre,lp,pan))


import os
def has(n):return os.path.exists(X+n+'.wav')
def IMPACT(t,pk,big=False):
  A(t-.3,'whoosh_low_1',-22,.05,.3,650)
  A(t,'hit_drop_1',pk,.14,.01,2600);A(t+.005,'boom_heavy',pk-4,.35 if not big else .6,.01,600)
  if big:A(t+.01,'bass_drum_orchestral',pk-3,.55,.01,480)

# ===== A: words =====
for t in [.52,.86,1.46]:A(t,'tap_tone_3',-22,.05,.005);A(t-.05,'whoosh_airy_1',-30,.15,.12,2500)
A(1.95,'whoosh_low_1',-27,.3,.25,700)
A(2.0,'like_pop_1',-21,.15,.01)                                   # the "o" fills red
A(2.05,'whoosh_low_2',-21,.85,.85,900)                            # zoom-through riser into the o
IMPACT(2.88,-12,True)                                               # opens on the fries
# ===== C: fries =====
for k,t in enumerate([3.05,3.35,3.75,4.2,4.7]):A(t,f'apple_bite_{k%3+1}',-22,.25,.02,6000,pan=(-.3 if k%2 else .3))
for i in range(10):A(3.15+i*.055+.25,f'tap_tone_{i%6+1}',-27,.04,.005,pan=(i-4.5)*.08)   # letters land
# ===== D: cheese card =====
A(5.0,'whoosh_heavy_1',-22,.3,.3,1200);A(6.0,'thump_soft_1',-19,.15,.01)
A(5.7,'pan_sizzle_1',-22,1.9,.3,7000)
for i in range(5):A(6.05+i*.07+.2,f'tap_tone_{i+1}',-26,.04,.005)
# ===== E: cola =====
A(7.62,'whoosh_low_1',-21,.25,.25,900);A(7.72,'can_open_1',-19,.5,.02)
A(7.9,'drink_pour_1',-20,2.1,.1,9000)
A(8.05,'ice_cubes_1',-19,.35,.01);A(8.45,'ice_cubes_2',-21,.35,.01);A(9.0,'ice_cubes_3',-23,.35,.01)
A(8.7,'straw_bubbles_1',-26,1.0,.1,8000)
# ===== F: green panel, words =====
A(9.9,'whoosh_heavy_2',-21,.3,.3,1000);A(10.52,'thump_soft_2',-19,.15,.01)
for t in [10.3,10.62,11.4,11.72]:A(t,'tap_tone_2',-21,.05,.005)
A(11.22,'whoosh_airy_2',-27,.12,.1,3000)
# ===== G: combo card =====
A(12.1,'whoosh_low_2',-22,.3,.3,900);A(12.85,'land_soft',-19,.15,.01);A(12.4,'tap_tone_4',-23,.05,.005)
A(12.9,'water_sizzle_1',-28,1.0,.2,6000)
# ===== H: end tile =====
A(14.4,'whoosh_low_1',-23,.4,.35,800);A(14.97,'like_pop_2',-17,.15,.01);A(15.0,'success_done_1',-21,.6,.01);A(15.02,'tap_tone_5',-22,.05,.005)
# ---------------- render ----------------
acc=np.zeros((N,2),np.float32)
def counting(dur,f0,f1):
  out=np.zeros((int(dur*SR)+SR//5,2),np.float32);rng=np.random.default_rng(3);t=0.0;i=0
  while t<dur:
    u=t/dur;rate=18+22*u;f=f0+(f1-f0)*u;n=int(.035*SR);tt=np.arange(n)/SR
    tick=np.sin(2*np.pi*f*tt)*np.exp(-tt*120)+.5*np.sin(2*np.pi*f*2.01*tt)*np.exp(-tt*160)
    nz=rng.standard_normal(n)*np.exp(-tt*600)*.6;x=(tick+nz)*(.55+.45*u);p=.5+.35*np.sin(i*1.7)
    j=int(t*SR);out[j:j+n,0]+=x*(1-p)*1.4;out[j:j+n,1]+=x*p*1.4;t+=1/rate;i+=1
  return out/np.abs(out).max()*.89
for (t,n,g,l,pre,lp,pan) in E:
  if n.startswith('count:'):
    _,d_,a_,b_=n.split(':');seg=counting(float(d_),float(a_),float(b_))*10**((g-12)/20);i0=int(t*SR)
  else:
    pk,d,mx=src(n);a=cache[n];cut=max(0.0,pk-pre);end=min(pk+l,d);seg=a[int(cut*SR):int(end*SR)].copy()
    if len(seg)<10:continue
    if lp:seg=lowpass(seg,lp)
    fi=min(len(seg),int((.006 if pre<.1 else .08)*SR));seg[:fi]*=np.linspace(0,1,fi)[:,None]
    fo=min(len(seg),int(.1*SR));seg[-fo:]*=np.linspace(1,0,fo)[:,None]
    m=float(np.abs(seg).max())+1e-6;seg*=10**(g/20)*.89/m;i0=int((t-(pk-cut))*SR)
  if pan:seg=seg*np.array([1-max(0,pan),1+min(0,pan)],np.float32)
  if i0<0:seg=seg[-i0:];i0=0
  i1=min(N,i0+len(seg));acc[i0:i1]+=seg[:i1-i0]
def wr(f,a):
  w=wave.open(f,'wb');w.setnchannels(2);w.setsampwidth(2);w.setframerate(SR);w.writeframes((np.clip(a,-1,1)*32767).astype(np.int16).tobytes());w.close()

def wr(f,a):
  w=wave.open(f,'wb');w.setnchannels(2);w.setsampwidth(2);w.setframerate(SR);w.writeframes((np.clip(a,-1,1)*32767).astype(np.int16).tobytes());w.close()

wr(O+'sfx_raw.wav',acc)
subprocess.run(['ffmpeg','-v','error','-y','-i',O+'sfx_raw.wav','-af','loudnorm=I=-16:TP=-1.5:LRA=11,alimiter=limit=0.84:level=false','-t','16.0','-ar','48000','-ac','2',O+'mix.wav'],check=True)
print('eventi',len(E))
