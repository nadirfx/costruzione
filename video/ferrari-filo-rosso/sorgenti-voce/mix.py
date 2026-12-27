# Voice first: effects ducked under it, at least 6 dB below on every word; -14 LUFS
import numpy as np,wave,subprocess,json,re,sys
SR=48000;D=48.6;O=sys.argv[1]
def rd(p):
    w=wave.open(p);a=np.frombuffer(w.readframes(w.getnframes()),np.int16).astype(np.float64)/32768;return a.reshape(-1,w.getnchannels())
v=rd('voce/voce.wav')[:,0];N=int(D*SR);v=np.pad(v,(0,max(0,N-len(v))))[:N];fx=rd(O+'/fx.wav')[:N];fx=np.pad(fx,((0,N-len(fx)),(0,0)))
def env(x,ms):
    n=int(SR*ms/1000);return np.sqrt(np.convolve(x**2,np.ones(n)/n,'same'))
ve=env(v,120);duck=1/(1+(ve/ve.max()*3.2)**1.3)            # up to about -12 dB while he speaks
fx=fx*duck[:,None]
W=json.load(open('voce/parole.json'))
db=lambda a:20*np.log10(np.sqrt(np.mean(a**2))+1e-9)
g=.62
for _ in range(20):   # lower until every word keeps 6 dB over the effects
    d=[db(v[int(a*SR):int(b*SR)])-db(fx[int(a*SR):int(b*SR)].mean(1)*g) for a,b,*_ in W if b-a>.08]
    if min(d)>=6.3: break
    g*=.92
print('effetti gain %.2f · margine minimo %.1f dB, mediano %.1f dB'%(g,min(d),np.median(d)))
m=v[:,None]+fx*g
def wr(p,x):
    w=wave.open(p,'wb');w.setnchannels(2);w.setsampwidth(2);w.setframerate(SR);w.writeframes((x.clip(-1,1)*32767).astype('<i2').tobytes());w.close()
def lufs(p):
    e=subprocess.run(['ffmpeg','-hide_banner','-nostats','-i',p,'-af','ebur128=peak=true','-f','null','-'],capture_output=True,text=True).stderr
    return float(re.findall(r'I:\s+(-?[\d.]+) LUFS',e)[-1]),float(re.findall(r'Peak:\s+(-?[\d.]+)',e)[-1])
wr(O+'/m0.wav',m*.7);G=0.
for _ in range(5):
    subprocess.run(['ffmpeg','-v','error','-y','-i',O+'/m0.wav','-af',f'volume={G}dB,alimiter=limit=0.82:attack=4:release=60:level=false',O+'/mix.wav'],check=True)
    I,P=lufs(O+'/mix.wav')
    if abs(I+14)<.15: break
    G+=-14-I
print('mix',I,'LUFS picco',P)
