# Cinema sound design: only recorded sounds (Epidemic Sound, ids in LEGGIMI.md), few and in a hierarchy.
# usage: sfx_cinema.py <folder with the mp3 files> <out.wav>
import numpy as np,json,subprocess,sys,wave,scipy.signal as sg
SR=48000;D=55.4;N=int(SR*D);B=np.zeros((N,2));src=sys.argv[1]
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
hv=body(load('boom_heavy'),6,.9);dp=body(load('boom_deep'),4,.9);br=body(load('braam'),4,.7);ex=body(load('explosion')[int(7.9*SR):],5,.8)
wm=filt(load('whoosh_med'),'low',6500);wd=body(load('whoosh_deep'),3,.4);jet=filt(load('jet'),'low',7500);so=filt(load('sonar'),'low',5000);da=filt(load('data'),'low',7000);da/=np.abs(da).max()
he=body(load('heart')[int(.05*SR):],5,1.2);ri=load('riser');key=filt(load('key'),'low',7000);key/=np.abs(key).max();snd=load('send')
def swell(x,a,b): return fade(x,a,b)
# 1 hook: dark brass already open at frame 0, a breath, then the hit on CUBA
put(0,swell(br[:int(1.25*SR)],.01,.35),-7);put(1.44,tail(hv,1.1),0,at=.05);put(1.44,tail(ex,1.4),-6,at=.30)
# scene moves: soft air alternating side and pitch
for k,t in enumerate([2.08,4.42,10.92,14.66,21.60,24.02,32.0,35.98,39.18,45.90,49.30,51.92]):
    r=[1.0,1.14,.92,1.22][k%4];put(t-.05,pitch(wm,r),-9,pan=.35*(-1)**k,at=.86*r)
put(3.52,tail(dp,.7),-3,at=.05)
# 2 Havana at night: only a sonar in the dark
put(4.80,so,-13,pan=-.2);put(6.02,so,-17,pan=.3);put(6.0,tail(dp,.8),-5,at=.05)
# 3 the jet crosses left to right
j3=fade(jet[int(6.6*SR):int(10.9*SR)],.5,1.4);p=np.linspace(-.7,.7,len(j3));j3=j3*np.stack([np.sqrt(1-p),np.sqrt(1+p)],1);put(6.62,j3,-5)
put(7.22,tail(hv,.9),-3,at=.05)
for q in range(16): put(8.42+q*.038,pitch(key,1.5),-19+q*.4,pan=.4*(-1)**q)
put(9.02,tail(dp,.8),-3,at=.05)
# 4 target lock
for t in (11.05,11.35,11.62): put(t,da[int(.25*SR):int(.42*SR)]*np.linspace(1,0,int(.17*SR))[:,None],-17)
put(13.09,tail(dp,.7),-4,at=.05);put(13.64,tail(hv,1),-3,at=.05)
# 5 map: long deep move, sonar on Cuba, data tick on the distance
put(16.9,wd,-9,at=1.9);put(17.53,tail(hv,.9),-3,at=.05);put(17.53,so,-15);put(18.5,da,-17,at=.4);put(19.18,tail(dp,.6),-6,at=.05)
# 6-8 January, oil, blackout: steps that grow
put(21.03,pitch(wm,.8),-13,pan=.2,at=.69);put(22.87,tail(hv,1),-3,at=.05);put(24.87,tail(dp,.6),-4,at=.05);put(25.02,tail(dp,.5),-6,at=.05);put(25.31,tail(hv,.6),-4,at=.05)
put(26.03,tail(pitch(dp,1.35),.9),-2,at=.05)
# 9 the bombs: riser, hole, explosion
put(27.44,fade(ri[:int(2.25*SR)],.05,.03),-6,at=2.19);put(27.53,fade(ex[:int(3.2*SR)],.002,1.8),2,at=.30);put(27.53,tail(hv,1.3),1,at=.05)
# 10 silence, then only a heart until the question
put(28.55,tail(dp,.6),-6,at=.05);put(29.35,fade(he[:int(1.35*SR)],.01,.1),-6)
put(30.79,tail(dp,.6),-4,at=.05);put(31.25,fade(br[:int(1.6*SR)],.003,.9),-3,at=.03);put(31.25,tail(hv,.9),0,at=.05)
put(29.10,wd,-12,at=1.9)
put(33.62,pitch(key,1.4),-10);put(33.74,pitch(key,1.2),-8)
# 11-13
put(33.39,tail(dp,.6),-5,at=.05);put(34.95,so,-15);put(35.39,tail(hv,1),-2,at=.05)
put(36.91,tail(dp,.6),-6,at=.05);put(38.37,tail(dp,.7),-4,at=.05);put(40.35,tail(dp,.6),-5,at=.05);put(41.08,tail(hv,1.2),0,at=.05);put(41.08,tail(ex,.9),-7,at=.30)
# 14 it is over... unless
put(43.12,tail(dp,.7),-4,at=.05);put(44.40,fade(ri[int(.9*SR):int(2.25*SR)],.1,.03),-10,at=1.29);put(44.46,tail(hv,1),-2,at=.05);put(44.94,fade(he[:int(1.0*SR)],.01,.1),-6)
# 15 the last move
put(46.78,tail(dp,.6),-5,at=.05);put(47.72,tail(dp,.6),-5,at=.05);put(48.60,fade(ri[int(.7*SR):int(2.25*SR)],.1,.03),-8,at=1.49);put(48.64,fade(br[:int(2.2*SR)],.003,1.5),-2,at=.03);put(48.64,tail(hv,1.3),1,at=.05)
# 16 call to action: keyboard and send
put(51.22,tail(dp,.6),-6,at=.05);put(51.96,tail(dp,.6),-5,at=.05)
for q in range(5): put(52.40+q*.072,pitch(key,[1,1.07,.96,1.04,1.1][q]),-9)
put(53.0,snd,-9);put(53.40,tail(dp,.7),-4,at=.05)
B=filt(B,'high',28);B=np.tanh(B*1.1)/1.1;B*=.7/np.abs(B).max()
w=wave.open(sys.argv[2],'wb');w.setnchannels(2);w.setsampwidth(2);w.setframerate(SR);w.writeframes((B*32767).astype('<i2').tobytes());w.close();print('ok')
