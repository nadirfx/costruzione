# Cinema sound design: only recorded sounds (Epidemic Sound, ids in LEGGIMI.md), few and in a hierarchy.
# usage: sfx_cinema.py <folder with the mp3 files> <out.wav>
import numpy as np,json,subprocess,sys,wave,scipy.signal as sg
SR=48000;D=48.6;N=int(SR*D);B=np.zeros((N,2));src=sys.argv[1]
def load(n):
    x=np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',f'{src}/{n}.mp3','-ac','2','-ar','48000','-f','f32le','-'],capture_output=True,check=True).stdout,np.float32).reshape(-1,2).astype(float);return x/np.abs(x).max()
def filt(x,k,f,o=2): return sg.sosfilt(sg.butter(o,f,k,fs=SR,output='sos'),x,axis=0)
def pitch(x,r):  # r>1 = lower and longer
    return sg.resample(x,int(len(x)*r),axis=0)
def body(x,drive=5,amt=.55):  # deep booms get warm harmonics so that a phone can play them too
    h=filt(np.tanh(x*drive),'band',[140,900]);h/=np.abs(h).max()+1e-9;return x+amt*h
def fade(x,a=.004,b=.05):
    n,m=int(a*SR),int(b*SR);x=x.copy();x[:n]*=np.linspace(0,1,n)[:,None];x[-m:]*=np.linspace(1,0,m)[:,None]**2;return x
def tail(x,s):
    n=int(s*SR);t=np.arange(n)/SR;return fade(x[:n],.002,.15)*np.exp(-t*2.6/s)[:,None]
def put(t,x,db,pan=0,at=0):  # `at` = second inside the sound that must fall on t
    i=int((t-at)*SR);
    if i<0: x=x[-i:];i=0
    j=min(N,i+len(x));
    if j>i: B[i:j]+=x[:j-i]*10**(db/20)*np.array([np.sqrt(1-pan),np.sqrt(1+pan)])
hv=body(load('boom_heavy'),6,.9);dp=body(load('boom_deep'),4,.9);lo=body(load('low_hit'),6,.5)
wm=filt(load('whoosh_med'),'low',6500);wd=body(load('whoosh_deep'),3,.4);wa=body(load('whoosh_airy'),3,.4)
ck=filt(load('clock'),'low',5200);ck/=np.abs(ck[:SR]).max();tk=fade(ck[:int(.12*SR)],.0005,.05);tk2=fade(ck[int(.98*SR):int(1.12*SR)],.0005,.05)
sand=filt(load('sand'),'low',7000);sand/=np.abs(sand).max();pp=load('pop')[int(.0*SR):int(.09*SR)];pp=fade(pp/np.abs(pp).max(),.0005,.03);key=filt(load('key'),'low',7000);key/=np.abs(key).max();snd=load('send');ri=load('riser')
ev=json.load(open('events.json'));sc=sorted([e for e in ev if e[0]=='scene'],key=lambda e:e[1])
# opening: the car arrives on one deep wave, already moving at frame 0; the hit falls on the name
put(0.10,fade(wd[:int(1.55*SR)],.03,.55),-6,at=.80)
put(1.0,tail(hv,1.0),-1,at=.05)
# scene moves: soft air, alternating side and pitch; into black: riser and a big boom
for k in range(1,len(sc)):
    t,dark=sc[k][1],sc[k][2];new=dark and not sc[k-1][2]
    if new:
        put(t-.05,ri,-7,at=2.2);put(t,fade(hv,.002,1),-2,at=.05)
    else: put(t-.18,pitch(wm,[1.0,1.14,.92,1.22][k%4]),-10 if k%3 else -8,pan=(-.35 if k%2 else .35),at=.86*[1.0,1.14,.92,1.22][k%4])
BIG={2.8:hv,4.52:lo,8.7:hv,10.54:hv,16.3:dp,22.48:hv,28.66:hv,43.59:dp,44.24:hv,46.05:dp}
for e in ev:
    k,t=e[0],e[1]
    if t<0 or (k=='kw' and t==1): continue
    if k=='kw':
        x=BIG.get(t);put(t,tail(x if x is not None else dp,1.0 if x is hv else .75),-1 if x is hv else -5,at=.10 if x is lo else .05)
    elif k=='count':
        if e[3]:
            for q in range(4): put(t+e[2]*q/3,tk if q%2 else tk2,-7)
        else:
            n=max(6,int(e[2]*11))
            for q in range(n): u=q/(n-1);put(t+(1-(1-u)**1.8)*e[2],tk if q%2 else tk2,-17+4*u,pan=.15*(-1)**q)
        put(t+e[2],fade(dp,.002,.4),-4,at=.05)
    elif k=='mot': put(t,fade(dp,.002,.4),-6,at=.05)
    elif k=='prod' and e[2]:
        put(t,fade(sand[:int(1.35*SR)],.15,.4),-15)
        for q in range(4): put(t+.45+q*.30,tk if q%2 else tk2,-11)
    elif k=='prod': put(t+.15,fade(wd,.02),-8,pan=-.3,at=.80)
    elif k=='stairs':
        for q in range(5): put(t+.12+q*(e[2]-.2)/4.6,pitch(tk,1.25-.09*q),-8)
    elif k=='pill': put(t,pp,-12)
    elif k=='chip': put(t,pp,-10)
    elif k=='x3': put(t+.1,fade(filt(wa,'high',90),.05),-3,at=1.5)
    elif k=='com':
        put(t,key,-9);put(t+.12,pitch(key,1.06),-9);put(t+.55,snd,-11)
B=filt(B,'high',28);B=np.tanh(B*1.1)/1.1;B*=.7/np.abs(B).max()
w=wave.open(sys.argv[2],'wb');w.setnchannels(2);w.setsampwidth(2);w.setframerate(SR);w.writeframes((B*32767).astype('<i2').tobytes());w.close();print('ok')
