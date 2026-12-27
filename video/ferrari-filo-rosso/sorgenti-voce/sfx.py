# Sound design procedurale per la prova Ferrari (solo effetti, niente musica)
import numpy as np, json, re, subprocess, sys
SR=48000; T=48.6; N=int(SR*T)
L=np.zeros(N); R=np.zeros(N)
rng=np.random.default_rng(7)
import scipy.signal as sg
def band(x,lo,hi,o=2): return sg.sosfilt(sg.butter(o,[lo,hi],'band',fs=SR,output='sos'),x)
def nrm(x): return x/(np.abs(x).max()+1e-9)
def sat(x,d): return np.tanh(x*d)/np.tanh(d)
def env(n,a,d):  # attack/decay envelope in samples
    e=np.ones(n); a=max(1,int(a)); e[:a]=np.linspace(0,1,a); e[a:]=np.exp(-np.linspace(0,1,n-a)*d); return e
def add(t,sig,gain=1.0,pan=0.0):
    i=int(t*SR); j=min(N,i+len(sig)); 
    if i>=N or j<=0: return
    s=sig[:j-i]*gain; L[i:j]+=s*np.sqrt((1-pan)/2); R[i:j]+=s*np.sqrt((1+pan)/2)
def lp(x,a):  # one-pole lowpass, a in 0..1 (array or scalar)
    y=np.zeros_like(x); v=0.0; a=np.broadcast_to(a,x.shape)
    for k in range(len(x)): v+=a[k]*(x[k]-v); y[k]=v
    return y
def whoosh(dur=0.6,up=True):
    # air moving past: noise through a resonance that rises and falls, plus a low body
    n=int(dur*SR); u=np.linspace(0,1,n); x=rng.standard_normal(n+SR//10)[:n]
    lay=[(250,700,1.4),(600,1800,2.2),(1500,5200,3.6)]
    y=sum(nrm(band(x,a,b))*np.sin(np.pi*u**.8)**p for a,b,p in lay)
    return nrm(y)
def tick(f=2600,dur=0.025):
    n=int(dur*SR); t=np.arange(n)/SR; return nrm(np.sin(2*np.pi*f*t)*env(n,SR*0.001,18)+.6*nrm(band(rng.standard_normal(n),2500,8000))*np.exp(-t*420))
def impact(dur=0.7,f0=70):
    # four layers: sub, punch at 120-260 Hz (what a phone can play), knock, air tail
    n=int(dur*SR); t=np.arange(n)/SR
    sub=np.sin(2*np.pi*np.cumsum(f0*np.exp(-t*6)+38)/SR)*env(n,SR*0.002,7)
    punch=sat(np.sin(2*np.pi*np.cumsum(190*np.exp(-t*26)+f0*1.9)/SR)*np.exp(-t*15),2.6)
    knock=nrm(band(rng.standard_normal(n),700,2600))*np.exp(-t*85)
    air=nrm(band(rng.standard_normal(n),1800,7000))*np.exp(-t*16)
    return nrm(.55*sub+.85*punch+.5*knock+.12*air)
def boom(dur=1.6):
    n=int(dur*SR); t=np.arange(n)/SR; s0=np.sin(2*np.pi*np.cumsum(45*np.exp(-t*1.5)+28)/SR)*env(n,SR*0.01,3.5)
    grow=sat(np.sin(2*np.pi*np.cumsum(120*np.exp(-t*3)+70)/SR),3)*env(n,SR*.004,5)
    return nrm(.7*s0+.6*grow+.25*nrm(band(rng.standard_normal(n),200,1400))*env(n,SR*.004,7))
def riser(dur=1.2):
    n=int(dur*SR); u=np.linspace(0,1,n); y=lp(rng.standard_normal(n),0.01+0.3*u**2); return y*u**2/(np.abs(y).max()+1e-9)
def chime(f=880,dur=1.4):
    n=int(dur*SR); t=np.arange(n)/SR; s=sum(np.sin(2*np.pi*f*h*t)/h for h in (1,2.01,3.02))*env(n,SR*0.003,4); return s/2

def engine(dur=1.6,f0=70,f1=190):
    # firing pulses with uneven cylinders, exhaust resonances, saturation and intake noise; a blip, then the rev falls
    n=int(dur*SR); t=np.arange(n)/SR; u=t/dur
    f=f0+(f1-f0)*(np.exp(-((u-.18)/.10)**2)*.55+np.exp(-((u-.52)/.22)**2)); f*=1+.012*np.sin(2*np.pi*13*t)
    ph=np.cumsum(f)/SR; cyl=np.array([1,.82,.95,.74,.9,.8])[(ph.astype(int))%6]
    p=np.exp(-(ph%1)*7)*cyl; p=p-np.mean(p)
    y=1.0*nrm(band(p,90,320))+.9*nrm(band(p,420,900))+.55*nrm(band(p,1300,3200))
    y=sat(y,1.6)+.22*nrm(band(rng.standard_normal(n),500,3500))*(.4+.6*(f-f0)/(f1-f0))
    return nrm(y*np.minimum(1,u*14)*(1-np.clip((u-.62)/.38,0,1))**1.6)
# hit times exported from the page: every sound sits on the spoken word
ev=json.load(open('events.json'))
scenes=[e for e in ev if e[0]=='scene']
def pop(f=520,dur=0.16):
    n=int(dur*SR); t=np.arange(n)/SR; return np.sin(2*np.pi*np.cumsum(f*(1+.9*np.exp(-t*45)))/SR)*env(n,SR*0.002,9)
add(0.0,impact(0.9,62),0.55); add(0.0,whoosh(0.5),0.25); add(0.05,engine(1.9,62,185),0.42,0.25)
for k,(_,t,dk) in enumerate(scenes[1:],1): add(t-0.5,whoosh(0.66),0.30,pan=(-0.4 if k%2 else 0.4))
for k in range(1,len(scenes)):
    if scenes[k][2] and not scenes[k-1][2]: add(scenes[k][1]-0.1,boom(),0.55)
prods=[e for e in ev if e[0]=='prod' and e[1]>0]
for e in prods:
    if not e[2]: add(e[1]-0.05,engine(1.8,85,260),0.42,-0.3)
    else:
        for q in range(4): add(e[1]+0.25+q*0.28,tick(1500 if q%2 else 1900,0.03),0.10)      # the hourglass ticks
for e in ev:
    kind,t=e[0],e[1]
    if t<0: continue
    if kind=='kw':
        add(t+0.01,impact(),0.42)
        for k in range(min(8,e[2])): add(t+k*0.023,tick(2400+k*90),0.045,pan=rng.uniform(-.3,.3))
    elif kind=='count':
        N_=4 if e[3] else 20
        for k in range(N_):
            u=k/max(1,N_-1); add(t+(u if e[3] else 1-(1-u)**2.2)*e[2],tick(2200 if e[3] else 3000,0.03),0.16 if e[3] else 0.07*(1-.4*u))
        add(t+e[2],impact(0.6,85),0.34)
    elif kind=='mot': add(t,impact(0.7,80),0.36)
    elif kind=='bar': add(t,whoosh(0.35),0.12)
    elif kind=='stairs':
        for k in range(5): add(t+0.12+k*(e[2]-.2)/4.6,tick(1300+k*160,0.05),0.17)
    elif kind=='pill': add(t,pop(420),0.16)
    elif kind=='chip': add(t,pop(560),0.20); add(t-0.05,whoosh(0.3),0.10)
    elif kind=='x3': add(t-0.45,riser(0.5),0.12); add(t,impact(1.0,58),0.30); add(t,whoosh(0.7),0.22)
    elif kind=='com':
        add(t-1.2,riser(1.2),0.14)
        for q in (0,0.12): add(t+q,tick(1700,0.035),0.22)
        add(t+0.55,pop(700,.2),0.28); add(t+0.57,chime(880),0.20)
# space: a short stereo room reverb on everything (makes the hits sound finished, not dry)
ir_n=int(0.9*SR); ir_t=np.arange(ir_n)/SR
irL=rng.standard_normal(ir_n)*np.exp(-ir_t*6.5); irR=rng.standard_normal(ir_n)*np.exp(-ir_t*6.5)
irL[:int(0.012*SR)]=0; irR[:int(0.017*SR)]=0
def conv(x,ir):
    m=len(x)+len(ir); F=1<<(m-1).bit_length(); return np.fft.irfft(np.fft.rfft(x,F)*np.fft.rfft(ir,F),F)[:len(x)]
wetL=conv(L,irL); wetR=conv(R,irR); k=0.16*np.abs(L).max()/(np.abs(wetL).max()+1e-9)
L=L+wetL*k; R=R+wetR*k
# gentle glue: soft clip
L=np.tanh(L*1.4)/1.4; R=np.tanh(R*1.4)/1.4
st=np.stack([L,R],1); st/=np.abs(st).max()+1e-9; st*=0.7
import wave
w=wave.open(sys.argv[1],'wb'); w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((st*32767).astype('<i2').tobytes()); w.close()
print('ok',len(ev),'eventi')
