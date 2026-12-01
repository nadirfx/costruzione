# Film sound design (earshot + Openverse/Wikimedia real recordings when available): every sound tied to a visible event, made with earshot (MIT, rendered in code).
# Rules: no music, effects >=6 dB under the voice, camera moves = LOW air only (low-passed), riser ends on the hit,
# flash = shutter, pieces locking = latch/clicks, counting = tick roll. No long high whooshes, no micro-bursts.
import subprocess,numpy as np,wave,math
O='/tmp/claude-0/-home-user-costruzione/f8f5e66a-bca6-52b8-a8d5-01ec917fceb6/scratchpad/film/';X='/tmp/claude-0/-home-user-costruzione/f8f5e66a-bca6-52b8-a8d5-01ec917fceb6/scratchpad/film/sfx/'
DUR=25.5;SR=48000;N=int(DUR*SR)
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



def SLAM(t,big=False,g=-12):IMPACT(t,g,big);A(t-.03,'whoosh_airy_1',-28,.12,.1,2500)
def TAP(t,g=-25):A(t,'tap_tone_3',g,.05,.005)
def WIPE(t,g=-23):A(t-.06,'whoosh_low_1',g,.3,.25,800)
def WORDS(t,n,st,g=-27):
  for i in range(n):A(t+i*st+.12,f'tap_tone_{i%6+1}',g,.04,.005,pan=(i-n/2)*.1)
# 1) the mark draws itself ray by ray, collapses, draws the ellipse
for k in range(12):A(max(0,-.2+k*.035+.12),f'hover_tone_{k%6+1}',-29,.04,.004,pan=((k%4)-1.5)*.3)
A(.05,'success_done_1',-25,.7,.01);A(1.4,'whoosh_low_2',-24,.35,.3,800);A(1.6,'whoosh_airy_2',-26,.5,.1,3000)
SLAM(1.86,True);WORDS(1.74,4,.06)
# 3) Non è pronto.
A(2.8,'whoosh_heavy_1',-21,.35,.3,1100);TAP(3.05);SLAM(3.34);WORDS(3.22,3,.07);A(3.75,'whoosh_low_2',-24,.4,.3,900);A(4.72,'whoosh_heavy_2',-21,.35,.3,1100)
# 4) Senza. + After Effects struck and dropped
TAP(5.12);SLAM(5.4);A(5.62,'paper_card_1',-21,.2,.02);A(6.05,'error_double',-18,.25,.01);A(6.08,'pencil_write_1',-24,.3,.02,7000)
A(6.42,'paper_rip_1',-20,.45,.02,7000);A(6.5,'whoosh_stick_1',-23,.2,.1,4000)
# 5) nemmeno Higgsfield + stamp
WIPE(6.98);TAP(7.1);SLAM(7.38,False,-13);A(7.78,'stamp_press_1',-11,.3,.01);A(7.79,'boom_heavy',-19,.3,.01,500)
# 6) Claude. letters converge around the globe, a shine passes
WIPE(8.48);A(8.55,'swell_air' if has('swell_air') else 'whoosh_low_1',-25,.9,.6,1500);TAP(8.65);TAP(8.82,-26)
A(8.95,'whoosh_rope_1' if has('whoosh_rope_1') else 'whoosh_airy_3',-23,.8,.1,3500)
for i in range(7):A(9.6+i*.06,f'tap_tone_{i%6+1}',-25,.04,.005,pan=(i-3)*.12)
SLAM(9.98,True,-11);A(10.1,'sparkle_burst',-27,.5,.02,8000);TAP(10.05,-26)
# 7) the prompt is typed and sent
WIPE(10.95);A(11.05,'paper_card_2',-21,.2,.02)
for i in range(22):A(11.36+i*.078,f'keyboard_desktop_{i%6+1}',-24,.06,.01,pan=((i%5)-2)*.08)
for k in range(4):A(13.0+k*.06,f'tap_tone_{k+1}',-25,.05,.005)
A(13.6,'click_mouse',-15,.08,.01);A(13.64,'send_lift',-20,.3,.05);A(13.7,'whoosh_heavy_3' if has('whoosh_heavy_3') else 'whoosh_heavy_1',-20,.35,.3,1100)
# 8) L'ha fatto. balloons
TAP(14.05);SLAM(14.35,True)
for i in range(11):A(14.2+i*.055+.05,f'like_pop_{i%4+1}',-22,.15,.01,pan=(i-5)*.08)
for k in range(6):A(14.15+k*.22+(k%3)*.03,f'bubblewrap_pop_{k%8+1}',-27,.12,.01,pan=(k%5-2)*.25)
# 9) Singolo frame. pixel build
WIPE(15.5);A(15.55,'count:1.0:800:1500',-25,0);TAP(15.62);TAP(15.84,-26);SLAM(16.32,False,-13)
for i in range(14):A(16.3+[0.02,.31,.12,.4,.07,.22,.36,.15,.27,.05,.41,.19,.33,.1][i],f'hover_tone_{i%6+1}',-26,.04,.004,pan=(i-7)*.07)
A(16.6,'count:1.1:1200:1900',-30,0)
# 10) Scrive codice. + live preview
WIPE(18.0);TAP(18.08);SLAM(18.36);SLAM(18.54,False,-14)
for i in range(18):A(18.86+i*.078,f'keyboard_mechanical_{i%8+1}',-25,.05,.01,pan=((i%5)-2)*.08)
for k,t_ in enumerate([19.3,19.55,19.8]):A(t_,f'like_pop_{k+1}',-24,.15,.01)
A(19.95,'whoosh_airy_2',-28,.3,.1,3000)
# 11) Soldi. sliced / Tempo.
WIPE(20.5);TAP(20.58);SLAM(20.84);A(20.86,'cash_register_open_1',-22,.9,.05);A(20.95,'page_turn_1',-26,.5,.05,6000)
A(21.28,'whoosh_stick_2',-20,.2,.1,4000);A(21.29,'knife_slice_1' if has('knife_slice_1') else 'paper_rip_1',-21,.3,.02,7000)
WIPE(21.5)
for k in range(10):A(21.62+k*.07+k*k*.004,f'clock_mechanical_{k%2+1}',-25,.1,.01)
TAP(21.6);SLAM(21.84)
# 12) commenta CLAUDE
WIPE(22.5,-25)
for k in range(12):A(22.55+k*.025+.1,f'hover_tone_{k%6+1}',-29,.04,.004,pan=((k%4)-1.5)*.3)
TAP(22.68);SLAM(23.0,True,-10);A(23.25,'whoosh_airy_3',-26,.5,.1,3000);TAP(23.45,-26)
A(23.6,'paper_card_3',-22,.2,.02)
for i in range(6):A(23.98+i*.083,f'keyboard_desktop_{i+1}',-23,.06,.01)
A(24.6,'click_mouse',-15,.08,.01);A(24.62,'notify_pop_1',-18,.5,.01);A(24.66,'success_triad_1',-19,.8,.01)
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
subprocess.run(['ffmpeg','-v','error','-y','-i',O+'sfx_raw.wav','-af','loudnorm=I=-16:TP=-1.5:LRA=11,alimiter=limit=0.84:level=false','-t','25.5','-ar','48000','-ac','2',O+'mix3.wav'],check=True)
print('eventi',len(E))
