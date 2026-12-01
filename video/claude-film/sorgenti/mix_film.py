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


def SLAM(t,big=False,g=-11):IMPACT(t,g,big);A(t-.02,'whoosh_airy_1',-27,.12,.1,2500)
def TAP(t,g=-24):A(t,'tap_tone_3',g,.05,.005)
def WIPE(t,g=-22):A(t-.08,'whoosh_low_1',g,.3,.25,800)
def LETTERS(t,n,st):
  for i in range(n):A(t+i*st,f'tap_tone_{i%6+1}',-28,.04,.005,pan=(i-n/2)*.06)
# 1-2: asterisk, ma che ROBA
A(.02,'like_pop_1',-18,.15,.01);A(.05,'success_done_1',-24,.6,.01)
for k in range(3):A(.25+k*.42,f'hover_tone_{k+1}',-27,.05,.005)
A(1.42,'whoosh_low_2',-23,.3,.3,800);TAP(1.55);A(1.6,'whoosh_airy_2',-26,.4,.1,3000);SLAM(1.78,True);LETTERS(1.75,4,.05)
# 3: il mondo NON È PRONTO
A(2.82,'whoosh_heavy_1',-20,.35,.3,1100);TAP(3.08);SLAM(3.33);LETTERS(3.3,12,.035);WIPE(3.78,-23);A(4.75,'whoosh_heavy_2',-20,.35,.3,1100)
# 4: SENZA, After Effects crossed out
TAP(5.15);SLAM(5.38);LETTERS(5.35,5,.045);A(5.6,'paper_card_1',-20,.2,.02);A(6.2,'error_double',-17,.25,.01);A(6.22,'paper_rip_1',-22,.35,.02,6000)
# 5: nemmeno HIGGSFIELD, NO stamp
WIPE(7.0);TAP(7.1);SLAM(7.3);LETTERS(7.3,10,.025);A(7.78,'stamp_press_1',-11,.3,.01);A(7.79,'boom_heavy',-18,.3,.01,500)
# 6: globe, solo con CLAUDE, glitch
WIPE(8.5);A(8.55,'swell_air' if has('swell_air') else 'whoosh_low_1',-25,.8,.6,1500);TAP(8.65);TAP(8.85,-26);SLAM(9.08,True,-10);LETTERS(9.05,6,.05)
for k in range(6):A(9.62+k*.026,f'hover_tone_{k%6+1}',-22,.03,.002,pan=((-1)**k)*.6)
for k in range(3):A(10.32+k*.026,f'hover_tone_{k+2}',-23,.03,.002,pan=((-1)**k)*.6)
TAP(10.0,-26)
# 7: chat writes the prompt
WIPE(10.95);A(11.05,'paper_card_2',-20,.2,.02)
for i in range(22):A(11.36+i*.078,f'keyboard_desktop_{i%6+1}',-23,.06,.01,pan=((i%5)-2)*.08)
for k in range(4):A(13.0+k*.08,f'like_pop_{k+1}',-21,.15,.01)
A(13.6,'click_mouse',-15,.08,.01);A(13.64,'send_lift',-20,.3,.05);A(13.7,'whoosh_heavy_3' if has('whoosh_heavy_3') else 'whoosh_heavy_1',-20,.35,.3,1100)
# 8: L'HA FATTO + bubbles
TAP(14.05);SLAM(14.28,True);LETTERS(14.25,10,.05)
for k in range(8):A(14.1+k*.17+(k%3)*.03,f'bubblewrap_pop_{k%8+1}',-24,.12,.01,pan=(k%5-2)*.25)
# 9: pixel grid SINGOLO FRAME
WIPE(15.5);A(15.55,'count:1.0:800:1500',-24,0);TAP(15.62);TAP(15.86,-25);SLAM(16.28);LETTERS(16.3,14,.03);A(16.6,'count:1.1:1200:1900',-29,0)
# 10: SCRIVE CODICE + code typing
WIPE(18.0);TAP(18.08);SLAM(18.33);SLAM(18.58,False,-13);LETTERS(18.3,6,.04)
for i in range(18):A(18.86+i*.078,f'keyboard_mechanical_{i%8+1}',-24,.05,.01,pan=((i%5)-2)*.08)
# 11: SOLDI (bills) then TEMPO (clock)
WIPE(20.5);TAP(20.58);SLAM(20.8);A(20.82,'cash_register_open_1',-21,.9,.05);A(20.9,'page_turn_1',-25,.5,.05,6000)
WIPE(21.5);for_=None
for k in range(10):A(21.62+k*.07+k*k*.004,f'clock_mechanical_{k%2+1}',-24,.1,.01)
TAP(21.6);SLAM(21.83)
# 12: commenta CLAUDE CTA
WIPE(22.5);A(22.55,'success_done_2',-21,.6,.01);TAP(22.68);SLAM(22.93,True,-10);LETTERS(22.9,6,.05);A(23.2,'whoosh_airy_3',-26,.4,.1,3000);TAP(23.45,-25)
A(23.6,'paper_card_3',-21,.2,.02)
for i in range(6):A(23.98+i*.083,f'keyboard_desktop_{i+1}',-22,.06,.01)
A(24.6,'click_mouse',-15,.08,.01);A(24.62,'notify_pop_1',-18,.5,.01);A(24.66,'success_triad_1',-19,.8,.01)

# ---- v2: new per-word animations ----
A(6.48,'paper_rip_1',-19,.45,.02,7000);A(6.5,'whoosh_stick_1',-22,.2,.1,4000);A(6.9,'thump_soft_1',-24,.15,.01)
A(7.8,'thump_soft_2',-18,.15,.01)
A(8.95,'whoosh_rope_1' if has('whoosh_rope_1') else 'whoosh_airy_3',-23,.7,.1,3500)
for i in range(6):A(9.05+i*.05+.55,f'tap_tone_{i+1}',-25,.04,.005)
for i in range(10):A(14.2+i*.065,f'like_pop_{i%4+1}',-21,.15,.01,pan=(i-4.5)*.08)
for i in range(14):A(16.3+((i*7.3)%1)*.0+[0.02,.31,.12,.4,.07,.22,.36,.15,.27,.05,.44,.19,.33,.1][i],f'hover_tone_{i%6+1}',-25,.04,.004,pan=(i-7)*.07)
for k in range(3):A(19.3+k*.25,f'like_pop_{k+1}',-23,.15,.01)
A(21.3,'whoosh_stick_2',-20,.2,.1,4000);A(21.32,'knife_slice_1' if has('knife_slice_1') else 'paper_rip_1',-21,.3,.02,7000)
for i in range(6):A(21.75+i*.05+.42,f'thump_soft_{i%3+1}',-25,.12,.01)
A(22.88,'whoosh_heavy_2',-22,.25,.3,1100)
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
subprocess.run(['ffmpeg','-v','error','-y','-i',O+'sfx_raw.wav','-af','loudnorm=I=-16:TP=-1.5:LRA=11,alimiter=limit=0.84:level=false','-t','25.5','-ar','48000','-ac','2',O+'mix.wav'],check=True)
print('eventi',len(E))
