# Open Design sound design (earshot + Openverse/Wikimedia real recordings when available): every sound tied to a visible event, made with earshot (MIT, rendered in code).
# Rules: no music, effects >=6 dB under the voice, camera moves = LOW air only (low-passed), riser ends on the hit,
# flash = shutter, pieces locking = latch/clicks, counting = tick roll. No long high whooshes, no micro-bursts.
import subprocess,numpy as np,wave,math
O='/tmp/claude-0/-home-user-costruzione/f8f5e66a-bca6-52b8-a8d5-01ec917fceb6/scratchpad/od/';X='/tmp/claude-0/-home-user-costruzione/f8f5e66a-bca6-52b8-a8d5-01ec917fceb6/scratchpad/od/sfx/'
DUR=28.0;SR=48000;N=int(DUR*SR)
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
# A — typing the request (keys every ~95 ms while the prompt fills), mascot hops press keys
PROMPT_N=(17,39);last=-1
for i in range(PROMPT_N[1]-PROMPT_N[0]):
  t=i/(PROMPT_N[1]-PROMPT_N[0])*2.55
  if t-last<.085:continue
  last=t;A(t+.02,f'keyboard_mechanical_{i%6+1}',-23,.06,.01,pan=((i%5)-2)*.08)
for t in (.7,1.25,1.9):A(t,'land_wood_1',-18,.15,.01,3000)
# results burst out of the bar
A(.74,'thump_appear_1',-16,.3);A(.76,'page_turn_1',-21,.25,.05,6000)
A(1.18,'paper_card_1',-16,.2);A(1.22,'paper_card_2',-19,.2)
A(1.9,'clapperboard_clap_1',-12,.3,.01)
A(2.72,'keyboard_space',-15,.3,.02) if has('keyboard_space') else A(2.72,'click_mouse',-15,.09,.01)
IMPACT(2.74,-8)
A(2.76,'sparkle_burst',-22,.5,.05,7000)
# B — pulled into the glass core, letters land, badges
A(3.2,'swell_air',-20,.25,.6,1500)
for k in range(3):A(3.52+k*.09,f'glass_tap_{k+1}',-19,.2,pan=(k-1)*.4)
A(3.92,'thump_soft_1',-16,.15);A(4.26,'thump_soft_2',-15,.15);IMPACT(4.27,-10)
A(5.24,'tap_tone_3',-15,.15);A(5.25,'thump_soft_3',-19,.12);A(5.92,'tap_tone_5',-15,.15);A(5.93,'thump_soft_1',-19,.12)
# fly through the glass into the request card
A(6.55,'glass_cheers',-19,.35,.02,6000);A(6.6,'whoosh_low_2',-20,.25,.3,700)
last=-1
for i in range(42):
  t=7.0+i/42*1.3
  if t-last<.08:continue
  last=t;A(t,f'keyboard_mechanical_{(i*3)%6+1}',-24,.06,.01,pan=((i%5)-2)*.07)
A(8.3,'click_mouse',-16,.09,.01)
A(8.46,'swell_air',-20,.1,.5,2500);A(8.5,'whoosh_heavy_1',-21,.25,.25,800)
# D — the four results
A(9.02,'lock_latch_1',-14,.12);A(9.12,'lock_latch_2',-17,.12);A(9.25,'tick_metal_1',-19,.1)
A(9.95,'whoosh_low_3',-21,.2,.2,700);A(10.1,'thump_soft_2',-15,.15);A(10.18,'paper_card_3',-19,.2)
A(10.5,'cards',-14,.5,.05)
A(11.3,'bicycle_freewheel',-20,.9,.05,2500);A(11.68,'thump_appear_2',-14,.3);IMPACT(11.69,-11)
# E — the absurd part: spotlight, near silence
A(12.6,'switch_industrial',-13,.45,.04,3500)
A(12.66,'land_wood_2',-19,.15,.01,2500)
# F — 151 tiles flip in a wave + three panels
A(14.0,'count:.85:900:1700',-22,0)
IMPACT(14.06,-9,True)
A(16.12,'whoosh_low_1',-22,.15,.25,800);A(16.14,'thump_soft_1',-15,.15);A(16.6,'thump_soft_2',-15,.15);A(16.62,'paper_card_1',-20,.2);A(17.2,'thump_soft_3',-15,.15);A(17.22,'paper_card_2',-20,.2)
# G — one command
A(17.9,'whoosh_low_2',-21,.2,.3,700)
last=-1
for i in range(21):
  t=18.12+i/21*1.0
  if t-last<.08:continue
  last=t;A(t,f'keyboard_mechanical_{(i*5)%6+1}',-23,.06,.01)
A(18.9,'switch_power_strip_1',-20,.15);A(19.48,'lock_latch_1',-12,.15);A(19.49,'tick_metal_2',-16,.12);IMPACT(19.5,-12)
A(19.55,'success_rise',-15,.3)
A(18.9,'land_wood_3',-19,.15,.01,2500);A(19.48,'land_wood_1',-18,.15,.01,2500)
# H — ten windows spinning, then implosion into one canvas
A(20.05,'whoosh_heavy_2',-21,.25,.3,800);A(20.35,'land_wood_2',-19,.15,.01,2500)
for k in range(6):A(20.5+k*.21,f'whoosh_airy_{k%6+1}' if k%2 else 'swipe_hand' if has('swipe_hand') else 'whoosh_low_1',-24,.2,.1,1800,pan=((-1)**k)*.5)
A(21.6,'impact_suck',-14,.3,.25);IMPACT(22.0,-9,True);A(22.05,'glass_cheers',-19,.4,.02);A(22.2,'land_wood_3',-19,.15,.01,2500)
# I — CTA
A(22.95,'whoosh_low_3',-21,.25,.3,800);A(23.05,'thump_soft_1',-15,.15)
for k in range(6):A(23.9+k*.092,f'keyboard_mechanical_{k+1}',-20,.06,.01,pan=(k-2.5)*.08)
A(24.6,'click_mouse',-15,.09,.01);A(24.62,'send_lift',-18,.3);A(24.82,'notify_pair',-16,.3)
# real recordings from Wikimedia/Openverse, only if they downloaded (layered under earshot)
if has('wm_keyb'):A(.3,'wm_keyb',-27,1.8,.02,6000)
if has('wm_karabiner'):A(19.48,'wm_karabiner',-15,.25,.02)
if has('wm_glass'):A(3.6,'wm_glass',-19,.3,.02)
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

wr(O+'ev.wav',acc)
v,_=rd(O+'v.wav');v=np.vstack([v,np.zeros((max(0,N-len(v)),2),np.float32)])[:N];s=acc
hop=240;win=3600
def envf(x):m=(x**2).mean(1);c=np.convolve(m,np.ones(win)/win,'same')[::hop];return 10*np.log10(c+1e-12)
ve=envf(v);se=envf(s);need=np.where(ve>-55,np.minimum(0,(ve-10)-se),0.0);la=16
need=np.array([need[max(0,i-la):i+la+1].min() for i in range(len(need))]);sm=np.minimum(np.convolve(need,np.ones(6)/6,'same'),0)
gg=10**(np.repeat(sm,hop)[:N]/20);o=s*gg[:,None];wr(O+'sfx_safe.wav',o)
subprocess.run(['ffmpeg','-v','error','-y','-i',O+'v.wav','-i',O+'sfx_safe.wav','-filter_complex','[0:a]apad=whole_dur=28.0[v];[v][1:a]amix=inputs=2:normalize=0:duration=longest,loudnorm=I=-14:TP=-1.5:LRA=11,alimiter=limit=0.84:level=false','-t','28.0','-ar','48000','-ac','2',O+'mix.wav'],check=True)
vm=v.mean(1);om=o.mean(1);n=N
for thr,lab in [(-40,'normale'),(-50,'bordi parole')]:
  bad=tot=0;worst=-99
  for i in range(0,n-4800,4800):
    rv=20*np.log10(np.sqrt(np.mean(vm[i:i+4800]**2))+1e-7);rs=20*np.log10(np.sqrt(np.mean(om[i:i+4800]**2))+1e-7)
    if rv>thr:tot+=1;worst=max(worst,rs-rv);bad+=rs>rv-6
  print(f'controllo {lab}: {tot} tratti, troppo vicini {bad}, peggiore {worst:+.1f} dB')
print('eventi',len(E))
