# Sound design procedurale per la prova Ferrari (solo effetti, niente musica)
import numpy as np, json, re, subprocess, sys
SR=48000; T=34.0; N=int(SR*T)
L=np.zeros(N); R=np.zeros(N)
rng=np.random.default_rng(7)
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
    n=int(dur*SR); x=rng.standard_normal(n); u=np.linspace(0,1,n)
    cut=0.02+0.25*(np.sin(np.pi*u)**2); y=lp(x,cut); y=y-lp(y,0.01)
    e=np.sin(np.pi*u)**1.6; return y*e/ (np.abs(y).max()+1e-9)
def tick(f=2600,dur=0.025):
    n=int(dur*SR); t=np.arange(n)/SR; return np.sin(2*np.pi*f*t)*env(n,SR*0.001,18)
def impact(dur=0.7,f0=70):
    n=int(dur*SR); t=np.arange(n)/SR; f=f0*np.exp(-t*6)+38; ph=2*np.pi*np.cumsum(f)/SR
    body=np.sin(ph)*env(n,SR*0.002,7); cl=lp(rng.standard_normal(n),0.3)*env(n,1,60)*0.5; return body+cl
def boom(dur=1.6):
    n=int(dur*SR); t=np.arange(n)/SR; ph=2*np.pi*np.cumsum(45*np.exp(-t*1.5)+28)/SR
    return np.sin(ph)*env(n,SR*0.01,3.5)+lp(rng.standard_normal(n),0.02)*env(n,SR*0.01,4)*2
def riser(dur=1.2):
    n=int(dur*SR); u=np.linspace(0,1,n); y=lp(rng.standard_normal(n),0.01+0.3*u**2); return y*u**2/(np.abs(y).max()+1e-9)
def chime(f=880,dur=1.4):
    n=int(dur*SR); t=np.arange(n)/SR; s=sum(np.sin(2*np.pi*f*h*t)/h for h in (1,2.01,3.02))*env(n,SR*0.003,4); return s/2

# hit times exported from the page (index.html -> events())
ev=json.load(open('events.json'))
scenes=[e for e in ev if e[0]=='scene']
add(0.0,impact(0.9,62),0.5); add(0.0,whoosh(0.5),0.25)            # hook: hit on frame 0
for k,(_,t,dk) in enumerate(scenes[1:],1):                           # thread transitions
    if dk or scenes[k-1][2]: continue
    add(t-0.45,whoosh(0.62),0.32,pan=(-0.35 if k%2 else 0.35))
for e in ev:
    kind,t=e[0],e[1]
    if t<0.05: continue
    if kind=='kw':
        add(t+0.02,impact(),0.4)
        for k in range(min(8,e[2])): add(t+k*0.034,tick(2400+k*90),0.05,pan=rng.uniform(-.3,.3))
    elif kind=='count':
        for k in range(18):
            u=k/17; add(t+(1-(1-u)**2.2)*0.95,tick(3000,0.02),0.07*(1-0.5*u))
        add(t+0.98,tick(1800,0.05),0.12)
    elif kind=='mot': add(t,impact(0.6,90),0.3)
    elif kind=='prod': add(t-0.05,whoosh(0.5),0.22,pan=0.2)
    elif kind=='bar': add(t,whoosh(0.35),0.12)
    elif kind=='stairs':
        for k in range(5): add(t+0.12+k*0.19,tick(1400,0.04),0.13)
    elif kind=='pill': add(t,tick(1800,0.05),0.14); add(t,whoosh(0.3),0.08)
    elif kind=='cta': add(t-1.2,riser(1.2),0.18); add(t,chime(880),0.22); add(t,impact(0.9,60),0.35)
for _,t,dk in scenes:
    if dk: add(t-0.08,boom(),0.55)
def engine(dur=1.3,f0=55,f1=140):
    n=int(dur*SR); t=np.arange(n)/SR; u=t/dur
    f=f0+(f1-f0)*(1-np.exp(-u*4)); ph=2*np.pi*np.cumsum(f)/SR
    saw=sum(np.sin(k*ph)/k for k in range(1,9)); grit=lp(rng.standard_normal(n),0.08)*0.4
    e=np.minimum(1,u*8)*np.exp(-np.maximum(0,u-0.55)*5); y=(saw*0.5+grit)*e; return y/np.abs(y).max()
prods=[e[1] for e in ev if e[0]=='prod']
for k,t in enumerate(prods[:2]): add(max(0,t-0.1),engine(1.4,50+k*8,135+k*20),0.22,pan=(0.3 if k==0 else -0.3))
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
