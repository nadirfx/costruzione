# Prompt Master sound design (earshot + Openverse/Wikimedia real recordings when available): every sound tied to a visible event, made with earshot (MIT, rendered in code).
# Rules: no music, effects >=6 dB under the voice, camera moves = LOW air only (low-passed), riser ends on the hit,
# flash = shutter, pieces locking = latch/clicks, counting = tick roll. No long high whooshes, no micro-bursts.
import subprocess,numpy as np,wave,math
O='/tmp/claude-0/-home-user-costruzione/f8f5e66a-bca6-52b8-a8d5-01ec917fceb6/scratchpad/pm/';X='/tmp/claude-0/-home-user-costruzione/f8f5e66a-bca6-52b8-a8d5-01ec917fceb6/scratchpad/pm/sfx/'
DUR=49.5;SR=48000;N=int(DUR*SR)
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

# ===== 0: burning chat (hook) =====
for k,t in enumerate([0.0,.45,.9,1.35]):A(t,f'like_pop_{k%4+1}',-20,.15,.01,pan=(-.3 if k%2 else .3))   # bubble arrives
for k,t in enumerate([-.15,.35,1.05,1.5,1.95]):
  if t>=0:A(t,f'fire_whoosh_{k%3+1}',-22,.7,.15,3500,pan=(-.25 if k%2 else .25))                       # bubble catches fire
for k in range(6):A(.02+k*.45,f'tick_metal_{k%2+1}' if has(f'tick_metal_{k%2+1}') else 'tick_glass_1',-26,.1,.01)  # counter drops
IMPACT(2.46,-11,True);A(2.48,'sparkle_burst',-21,.5,.02,7000);A(2.2,'whoosh_heavy_1',-22,.3,.25,900)       # skill slam
A(3.32,'success_done_1',-19,.5,.01);A(3.34,'lock_latch_1',-19,.15)                                            # shield check
# ===== pixel transitions =====
for t in [3.9,8.95,16.0,26.33,33.24,36.7,42.98,46.55]:
  for k in range(5):A(t-.22+k*.07,f'hover_tone_{k%6+1}',-28,.05,.005,pan=(k-2)*.3)
  A(t-.1,'whoosh_airy_1' if has('whoosh_airy_1') else 'whoosh_low_1',-24,.25,.15,2500)
# ===== 1: name, stars, free =====
for k in range(6):A(3.88+k*.09,f'tap_tone_{k+1}',-25,.05,.005,pan=(k-2.5)*.15)                       # card assembles
A(4.66,'click_trackpad_1',-17,.08,.01);A(4.68,'toggle_up_1',-18,.15,.01);A(4.72,'success_rise',-23,.4)
A(5.05,'whoosh_low_1',-23,.35,.3,700);A(6.95,'whoosh_low_2' if has('whoosh_low_2') else 'whoosh_low_1',-23,.35,.3,700)  # camera pans (low air only)
A(5.7,'count:.8:900:1700',-23,0)                                                                              # stars counting
A(6.5,'coin_soft_1',-19,.3,.01);A(6.52,'sparkle_burst',-23,.4,.02,7000)
A(8.26,'stamp_press_1' if has('stamp_press_1') else 'hit_wood',-13,.3,.01);A(8.27,'boom_heavy',-20,.3,.01,500)  # GRATIS stamp
# ===== 2: problem =====
A(9.0,'error_fall_1',-20,.4,.01)
for i in range(11):A(9.78+i*.082,f'keyboard_desktop_{i%6+1}',-23,.06,.01,pan=((i%5)-2)*.08)               # typing the vague prompt
A(10.72,'click_mouse',-17,.08,.01);A(10.76,'send_lift',-21,.3,.05)
A(11.04,'paper_card_1',-19,.2,.02)                                                                            # result appears
A(12.44,'stamp_press_2' if has('stamp_press_2') else 'stamp_press_1',-14,.3,.01);A(12.46,'error_double',-18,.25,.01)  # "non era questo"
for k,t in enumerate([13.1,13.34,13.64]):A(t,'error_double',-18,.2,.01,pan=(k-1)*.3);A(t+.02,f'fire_whoosh_{k+1}',-24,.5,.1,3000)
A(13.1,'dial_click_1',-22,.1);A(13.5,'dial_click_2',-22,.1);A(13.85,'dial_click_3',-21,.1)              # gauge needle
A(14.74,'thump_appear_1',-16,.3,.01)                                                                          # big ?
# ===== 3: messy idea -> questions -> precise prompt =====
A(15.95,'paper_card_2',-19,.2,.02);A(16.15,'pencil_write_1',-24,1.5,.02,6000)
for k,t in enumerate([19.74,19.92,20.1]):A(t,f'next_step_{k+1}',-19,.2,.01,pan=(k-1)*.25)
A(20.5,'paper_ball_1' if has('paper_ball_1') else 'paper_rip_1',-24,.4,.05,5000)
for k in range(7):A(20.75+k*.08,f'tap_tone_{k%6+1}',-25,.05,.005,pan=(k-3)*.12)                     # prompt card builds
A(21.52,'success_triad_1',-19,.7,.01)
A(22.2,'whoosh_low_1',-25,.3,.3,600)
for k,t in enumerate([22.34,23.72,24.66]):A(t,f'tick_glass_{k%3+1}' if has(f'tick_glass_{k%3+1}') else 'tap_tone_1',-19,.2,.01);A(t+.02,'toggle_up_2',-22,.12,.01)
# ===== 4: 37 errors, memory =====
A(26.3,'thump_appear_2' if has('thump_appear_2') else 'thump_appear_1',-18,.3,.01)
A(27.45,'count:1.4:700:1500',-22,0)                                                                           # 37 tiles flip under the scan
A(28.85,'success_fifth',-18,.5,.01);A(28.87,'sparkle_burst',-24,.4,.02,7000)
A(29.4,'paper_card_3' if has('paper_card_3') else 'paper_card_1',-21,.2,.02)
for k,t in enumerate([29.98,30.3,30.6]):A(t,f'lock_latch_{k+1}',-17,.15,.01,pan=(k-1)*.2)
A(31.5,'error_fall_2',-20,.4,.01);A(32.3,'paper_rip_1',-23,.3,.02,5000)
A(32.5,'success_rise',-18,.5,.01)
# ===== 5: works with =====
A(33.3,'thump_soft_1',-18,.15,.01)
for k,t in enumerate([33.94,34.86,35.38,35.92]):A(t,f'like_pop_{k+1}',-18,.15,.01,pan=[-.35,.35,-.35,.35][k]);A(t+.01,f'tap_tone_{k+1}',-22,.05,.005)
# ===== 6: install =====
A(36.75,'thump_soft_2' if has('thump_soft_2') else 'thump_soft_1',-19,.15,.01)
for k in range(10):A(37.0+k*.1,f'clock_mechanical_{k%2+1}',-23,.12,.01)                                      # stopwatch runs
A(38.0,'coin_soft_2',-19,.3,.01)
A(38.16,'whoosh_stick_1',-21,.2,.1,4000);A(38.3,'land_soft' if has('land_soft') else 'thump_soft_1',-19,.15,.01)  # zip drops in
A(38.4,'count:.55:1100:1800',-25,0);A(38.95,'coin_soft_3',-20,.3,.01)                                       # download fills
for k in range(6):A(38.98+k*.08,f'tap_tone_{k+1}',-25,.05,.005,pan=(k-2.5)*.15)                       # window assembles
for t in [39.96,40.72,41.28]:A(t,'click_mouse',-15,.08,.01)
A(41.3,'whoosh_stick_2',-22,.2,.1,4000);A(41.45,'paper_card_1',-21,.15,.02);A(41.78,'toggle_up_1',-18,.15,.01)
IMPACT(42.2,-12);A(42.22,'success_triad_1',-17,.8,.01);A(42.24,'sparkle_burst',-21,.5,.02,7000)          # FATTO
# ===== 7: paying double =====
A(42.98,'paper_card_2',-20,.2,.02)
for k,t in enumerate([43.3,43.74,44.18,44.5,44.9]):A(t,f'typewriter_key_{k%3+1}' if has(f'typewriter_key_{k%3+1}') else 'tick_metal_1',-21,.12,.01)
A(45.6,'cash_register_open_1',-21,.9,.05)
A(45.68,'stamp_press_1' if has('stamp_press_1') else 'hit_wood',-12,.3,.01);IMPACT(45.68,-13)              # IL DOPPIO
# ===== 8: CTA =====
A(46.6,'whoosh_airy_1' if has('whoosh_airy_1') else 'whoosh_low_1',-24,.25,.15,2500)
for i in range(6):A(46.52+i*.075,f'keyboard_desktop_{i+1}',-22,.06,.01,pan=((i%5)-2)*.08)               # typing PROMPT
A(47.04,'click_mouse',-16,.08,.01);A(47.08,'send_lift',-20,.3,.05)
A(47.3,'notify_pop_1',-17,.5,.01)                                                                             # DM arrives
A(47.78,'like_pop_2',-19,.15,.01);A(47.4,'tap_tone_3',-22,.05,.005)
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
subprocess.run(['ffmpeg','-v','error','-y','-i',O+'v.wav','-i',O+'sfx_safe.wav','-filter_complex','[0:a]apad=whole_dur=49.5[v];[v][1:a]amix=inputs=2:normalize=0:duration=longest,loudnorm=I=-14:TP=-1.5:LRA=11,alimiter=limit=0.84:level=false','-t','49.5','-ar','48000','-ac','2',O+'mix.wav'],check=True)
vm=v.mean(1);om=o.mean(1);n=N
for thr,lab in [(-40,'normale'),(-50,'bordi parole')]:
  bad=tot=0;worst=-99
  for i in range(0,n-4800,4800):
    rv=20*np.log10(np.sqrt(np.mean(vm[i:i+4800]**2))+1e-7);rs=20*np.log10(np.sqrt(np.mean(om[i:i+4800]**2))+1e-7)
    if rv>thr:tot+=1;worst=max(worst,rs-rv);bad+=rs>rv-6
  print(f'controllo {lab}: {tot} tratti, troppo vicini {bad}, peggiore {worst:+.1f} dB')
print('eventi',len(E))
