# Taste Skill sound design: every sound tied to a visible event, made with earshot (MIT, rendered in code).
# Rules: no music, effects >=6 dB under the voice, camera moves = LOW air only (low-passed), riser ends on the hit,
# flash = shutter, pieces locking = latch/clicks, counting = tick roll. No long high whooshes, no micro-bursts.
import subprocess,numpy as np,wave,math
O='/tmp/claude-0/-home-user-costruzione/f8f5e66a-bca6-52b8-a8d5-01ec917fceb6/scratchpad/ts/';X='/tmp/claude-0/-home-user-costruzione/f8f5e66a-bca6-52b8-a8d5-01ec917fceb6/scratchpad/om/sfx48/'
DUR=29.0;SR=48000;N=int(DUR*SR)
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

import re,json
H=open('/tmp/claude-0/-home-user-costruzione/f8f5e66a-bca6-52b8-a8d5-01ec917fceb6/scratchpad/t3d/www/ts.html').read()
import ast;CAM=ast.literal_eval(re.search(r'const CAM=(\[\[.*?\]\]);',H,re.S).group(1))
def camAt(T):
  n=len(CAM);SL=[[0]+[(CAM[i+1][j]-CAM[i][j])/(CAM[i+1][0]-CAM[i][0]) for j in range(1,7)] for i in range(n-1)]
  def tan(i,j):
    if i==0 or i==n-1:return 0
    a,b=SL[i-1][j],SL[i][j]
    return 0 if a*b<=0 else 2/(1/a+1/b)
  T=min(max(T,0),CAM[-1][0]);i=0
  while i<n-2 and T>CAM[i+1][0]:i+=1
  a,b=CAM[i],CAM[i+1];h=b[0]-a[0];s=(T-a[0])/h
  h00=2*s**3-3*s*s+1;h10=s**3-2*s*s+s;h01=-2*s**3+3*s*s;h11=s**3-s*s
  return [h00*a[j]+h10*h*tan(i,j)+h01*b[j]+h11*h*tan(i+1,j) for j in range(1,7)]
def IMPACT(t,pk,big=False):
  A(t-.3,'whoosh_low_1',-21,.05,.3,700)
  A(t,'hit_drop_1',pk,.14,.01,2600);A(t+.005,'boom_heavy',pk-4,.35 if not big else .6,.01,650)
  if big:A(t+.01,'bass_drum_orchestral',pk-3,.55,.01,500)
# A — wall of identical pages, stamps
A(0.02,'thump_appear_1',-19,.3,.01,1800)
for i in range(9):A(1.15+i*.16,f'stamp_press_{i%2+1}',-21+(i%3==1)*1,.14,.01,4000,pan=((i%3)-1)*.45)
A(3.03,'rise_reverse',-20,.02,.55,2200)
IMPACT(3.04,-7,True)
for k in range(6):A(3.12+k*.075,f'tick_glass_{k+1}',-22,.1,.01,pan=((-1)**k)*.5)
A(3.62,'count:.62:1400:2400',-25,0)   # tiles snapping back into the page
A(3.3,'thump_soft_1',-18,.15);A(3.86,'lock_latch_1',-16,.12)
A(4.64,'tap_tone_3',-15,.15);A(4.65,'thump_soft_2',-19,.12);A(5.42,'tap_tone_5',-15,.15);A(5.43,'thump_soft_3',-19,.12)
# whip down to the drum
A(6.28,'whoosh_heavy_2',-18,.2,.3,900)
# drum: one click per face passing the window, latch on landing
import math
LAND=5*math.pi/3+4*math.pi
def dang(T):
  u=min(max((T-6.3)/1.38,0),1);return LAND*(1-(1-u)**3.2)
last=-1;prev=0
for k in range(1,800):
  t=6.3+k*0.002;f=int(dang(t)/(math.pi/3))
  if f>prev and t-last>=.07 and t<7.66:A(t,f'dial_click_{f%3+1}',-21,.06,.01,pan=.15*((-1)**f));last=t
  prev=max(prev,f)
A(7.68,'lock_latch_2',-13,.14);A(7.685,'hit_wood',-16,.12,.01,3000)
A(8.0,'page_turn',-18,.3,.05);A(8.45,'tap_tone_2',-17,.15)
for t in (8.74,8.9,9.06):A(t,'tick_wood_2',-18,.08)
A(9.14,'thump_soft_2',-17,.15)
for t in (9.26,9.36,9.46):A(t,'lock_latch_3' if t<9.4 else 'lock_latch_4',-17,.1)
A(9.62,'sparkle_burst',-23,.4,.05,6000)
A(10.42,'whoosh_low_2',-18,.2,.4,700)
# prints passing the camera: one shutter each
zs=[-3.6-i*2.9 for i in range(8)];tt=[i/1000 for i in range(10300,12600)];prevz=None
for t in tt:
  z=camAt(t)[2]
  for i,pz in enumerate(zs):
    if prevz is not None and prevz>pz+2.2>=z:A(t,f'camera_shutter_{i%6+1}',-20,.14,.01,pan=(.4 if i%2 else -.4))
  prevz=z
A(11.2,'tap_tone_4',-16,.15)
A(11.95,'thump_appear_2',-15,.3);A(12.0,'sparkle_burst',-21,.5,.05,7000)
A(12.55,'thump_soft_3',-20,.15);A(12.75,'tap_tone_6',-19,.12)
A(13.12,'switch_panel_2',-12,.15,.02);for_=[A(13.16+k*.08,f'bubblewrap_pop_{k+1}',-21,.08,pan=((-1)**k)*.3) for k in range(3)]
A(14.45,'whoosh_heavy_3',-18,.25,.3,800)
A(14.62,'switch_industrial',-13,.4,.04,3500)
A(14.75,'thump_appear_1',-16,.3)
A(15.74,'whoosh_low_3',-20,.2,.25,800);A(15.8,'switch_panel_1',-18,.15)
for k,t in enumerate((15.78,16.12,16.46,16.72)):A(t+.05,'jump_heavy_1' if k==0 else 'land_soft',-14 if k==0 else -16,.2,.01,2500,pan=[0,-.4,.2,.45][k]);A(t+.07,f'lock_latch_{k+1}',-18,.1,pan=[0,-.4,.2,.45][k])
A(18.5,'count:.85:2200:3000',-27,0)
A(19.0,'error_double',-17,.3,.02,pan=0);A(19.18,'tick_metal_1',-17,.1,pan=-.4);A(19.36,'error_double',-19,.3,.02,pan=.2);A(19.52,'tick_metal_2',-17,.1,pan=.45)
for k,t in enumerate((19.85,20.2,20.55,20.85)):A(t,'toggle_up',-19,.15,pan=[0,-.4,.2,.45][k]);A(t+.2,f'tap_tone_{k+5}',-17,.15,pan=[0,-.4,.2,.45][k])
A(21.08,'success_fifth',-14,.25)
A(21.62,'whoosh_heavy_1',-18,.25,.3,800)
POP=[(22.15,-1),(22.39,1),(22.63,-1),(22.87,1),(23.11,-1),(22.27,-1),(22.51,1),(22.75,-1),(22.99,1)]
for k,(t,s_) in enumerate(sorted(POP)):A(t,f'bubblewrap_pop_{k%8+1}',-18,.1,pan=.4*s_)
A(23.3,'impact_suck',-15,.25,.15);A(23.56,'success_rise',-16,.3)
A(24.15,'whoosh_low_1',-20,.25,.3,800);A(24.3,'thump_soft_1',-16,.15)
for k in range(4):A(25.0+k*.125,f'keyboard_laptop_{k+1}',-20,.05,.01,pan=(k-1.5)*.1)
A(25.7,'click_mouse',-16,.09,.01);A(25.72,'send_lift',-18,.3);A(25.92,'notify_pair',-17,.3)
# mascot: landings and hops (tied to the critter on screen)
for t,n,g in [(4.05,'land_soft',-18),(5.0,'land_soft',-18),(5.78,'land_soft',-18),(6.62,'land_soft',-20),(7.7,'jump_soft_1',-20),(8.1,'land_soft',-19),(8.6,'land_soft',-19),
  (12.85,'land_soft',-18),(12.93,'jump_soft_2',-21),(13.12,'jump_heavy_2',-16),(16.85,'land_soft',-18),(19.25,'land_soft',-20),(22.12,'land_soft',-18)]:A(t,n,g,.15,.01)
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
subprocess.run(['ffmpeg','-v','error','-y','-i',O+'v.wav','-i',O+'sfx_safe.wav','-filter_complex','[0:a]apad=whole_dur=29.0[v];[v][1:a]amix=inputs=2:normalize=0:duration=longest,loudnorm=I=-14:TP=-1.5:LRA=11,alimiter=limit=0.84:level=false','-t','29.0','-ar','48000','-ac','2',O+'mix.wav'],check=True)
vm=v.mean(1);om=o.mean(1);n=N
for thr,lab in [(-40,'normale'),(-50,'bordi parole')]:
  bad=tot=0;worst=-99
  for i in range(0,n-4800,4800):
    rv=20*np.log10(np.sqrt(np.mean(vm[i:i+4800]**2))+1e-7);rs=20*np.log10(np.sqrt(np.mean(om[i:i+4800]**2))+1e-7)
    if rv>thr:tot+=1;worst=max(worst,rs-rv);bad+=rs>rv-6
  print(f'controllo {lab}: {tot} tratti, troppo vicini {bad}, peggiore {worst:+.1f} dB')
print('eventi',len(E))
