# Archify sound design (earshot + Openverse/Wikimedia real recordings when available): every sound tied to a visible event, made with earshot (MIT, rendered in code).
# Rules: no music, effects >=6 dB under the voice, camera moves = LOW air only (low-passed), riser ends on the hit,
# flash = shutter, pieces locking = latch/clicks, counting = tick roll. No long high whooshes, no micro-bursts.
import subprocess,numpy as np,wave,math
O='/tmp/claude-0/-home-user-costruzione/f8f5e66a-bca6-52b8-a8d5-01ec917fceb6/scratchpad/ar/';X='/tmp/claude-0/-home-user-costruzione/f8f5e66a-bca6-52b8-a8d5-01ec917fceb6/scratchpad/ar/sfx/'
DUR=35.6;SR=48000;N=int(DUR*SR)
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


# ===== 0: wall of words -> map =====
for i in range(26):A(-1.0+i*.17,f'keyboard_desktop_{i%6+1}',-27,.06,.01,pan=((i%5)-2)*.08) if -1.0+i*.17>=0 else None
IMPACT(2.5,-11,True);A(2.52,'sparkle_burst',-21,.5,.02,7000);A(2.25,'whoosh_heavy_1',-22,.3,.25,900)
A(3.85,'paper_rip_1',-22,.4,.05,5000)
for k in range(6):A(4.0+k*.13,f'like_pop_{k%4+1}',-20,.15,.01,pan=[-.3,.3,-.3,.3,-.2,.2][k])
A(4.3,'success_rise',-22,.5,.01)
# ===== transitions =====
for t in [5.5,11.45,18.45,24.55,27.82,32.38]:
  for k in range(5):A(t-.22+k*.07,f'hover_tone_{k%6+1}',-28,.05,.005,pan=(k-2)*.3)
  A(t-.1,'whoosh_airy_1',-24,.25,.15,2500)
# ===== 1: name, stars, #1 =====
for k in range(6):A(5.43+k*.09,f'tap_tone_{k+1}',-25,.05,.005,pan=(k-2.5)*.15)
A(5.98,'success_done_1',-21,.5,.01)
A(6.72,'whoosh_low_1',-23,.35,.3,700);A(9.02,'whoosh_low_2',-23,.35,.3,700)
A(7.25,'count:.85:900:1700',-23,0);A(8.1,'coin_soft_1',-19,.3,.01);A(8.12,'sparkle_burst',-23,.4,.02,7000)
for i in range(3):A(9.3+i*.08,f'tap_tone_{i+2}',-23,.05,.005)
IMPACT(9.58,-12);A(9.6,'success_triad_1',-18,.7,.01)
# ===== 2: write -> page -> explore -> share =====
for i in range(14):A(11.98+i*.115,f'keyboard_desktop_{i%6+1}',-23,.06,.01,pan=((i%5)-2)*.08)
A(13.72,'click_mouse',-17,.08,.01);A(13.76,'send_lift',-21,.3,.05)
for k in range(7):A(14.22+k*.09,f'tap_tone_{k%6+1}',-25,.05,.005,pan=(k-3)*.12)
for k in range(6):A(14.85+k*.12,f'like_pop_{k%4+1}',-21,.15,.01,pan=[-.3,.3,-.3,.3,-.2,.2][k])
A(16.82,'click_mouse',-16,.08,.01);A(16.9,'whoosh_stick_1',-23,.2,.1,4000)
A(17.56,'click_mouse',-16,.08,.01);A(17.62,'notify_pop_1',-19,.4,.01)
# ===== 3: 10 types, one page, export =====
for i in range(10):A(18.52+i*.07,f'like_pop_{i%4+1}',-22,.15,.01,pan=(-.3 if i%2==0 else .3))
A(19.85,'paper_card_1',-20,.2,.02);for_=None
for k in range(6):A(19.85+k*.09,f'tap_tone_{k+1}',-26,.05,.005)
A(21.5,'paper_card_2',-21,.2,.02)
for k,t in enumerate([22.2,22.9,23.96]):A(t,f'next_step_{k+1}',-18,.2,.01);A(t+.02,'toggle_up_1',-22,.12,.01)
# ===== 4: use cases =====
for k,t in enumerate([25.22,26.46,27.1]):A(t,f'paper_card_{k+1}',-19,.2,.02);A(t+.02,f'like_pop_{k+1}',-21,.15,.01)
A(25.3,'pencil_write_1',-27,.7,.02,6000)
# ===== 5: install =====
A(27.86,'thump_soft_1',-19,.15,.01)
A(29.7,'keyboard_space',-20,.25,.02) if has('keyboard_space') else A(29.7,'tap_tone_3',-19,.05,.005)
A(29.72,'click_trackpad_1',-18,.08,.01)
for k,t in enumerate([30.4,30.85,31.3]):A(t,f'tick_glass_{k+1}',-20,.2,.01);A(t+.02,'toggle_up_2',-23,.12,.01)
IMPACT(31.72,-12);A(31.74,'success_triad_1',-17,.8,.01);A(31.76,'sparkle_burst',-21,.5,.02,7000)
# ===== 6: CTA =====
A(32.5,'whoosh_airy_2',-24,.25,.15,2500)
for i in range(5):A(32.74+i*.09,f'keyboard_desktop_{i+1}',-22,.06,.01,pan=((i%5)-2)*.08)
A(33.22,'click_mouse',-16,.08,.01);A(33.26,'send_lift',-20,.3,.05)
A(33.4,'notify_pop_1',-17,.5,.01);A(33.64,'tap_tone_3',-22,.05,.005);A(34.06,'like_pop_2',-19,.15,.01)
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
subprocess.run(['ffmpeg','-v','error','-y','-i',O+'v.wav','-i',O+'sfx_safe.wav','-filter_complex','[0:a]apad=whole_dur=35.6[v];[v][1:a]amix=inputs=2:normalize=0:duration=longest,loudnorm=I=-14:TP=-1.5:LRA=11,alimiter=limit=0.84:level=false','-t','35.6','-ar','48000','-ac','2',O+'mix.wav'],check=True)
vm=v.mean(1);om=o.mean(1);n=N
for thr,lab in [(-40,'normale'),(-50,'bordi parole')]:
  bad=tot=0;worst=-99
  for i in range(0,n-4800,4800):
    rv=20*np.log10(np.sqrt(np.mean(vm[i:i+4800]**2))+1e-7);rs=20*np.log10(np.sqrt(np.mean(om[i:i+4800]**2))+1e-7)
    if rv>thr:tot+=1;worst=max(worst,rs-rv);bad+=rs>rv-6
  print(f'controllo {lab}: {tot} tratti, troppo vicini {bad}, peggiore {worst:+.1f} dB')
print('eventi',len(E))
