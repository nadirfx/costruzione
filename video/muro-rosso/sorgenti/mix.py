# Voice first: effects ducked under it, at least 6 dB below on every word; -14 LUFS
import scipy.signal as sg,numpy as np,wave,subprocess,json,re,sys
SR=48000;D=18.6;O=sys.argv[1]
def rd(p):
    w=wave.open(p);a=np.frombuffer(w.readframes(w.getnframes()),np.int16).astype(np.float64)/32768;return a.reshape(-1,w.getnchannels())
v=rd('voce/voce.wav')[:,0];N=int(D*SR);v=np.pad(v,(0,max(0,N-len(v))))[:N];fx=rd(O+'/fx.wav')[:N];fx=np.pad(fx,((0,N-len(fx)),(0,0)))
def sm(x,ms):
    n=int(SR*ms/1000);w=np.hanning(n);return np.convolve(x,w/w.sum(),'same')
W=json.load(open('voce/parole.json'))
db=lambda a:20*np.log10(np.sqrt(np.mean(a**2))+1e-9)
TARGET=6.8   # every word keeps at least this many dB over the effects; elsewhere they come up to full level
g=float(sys.argv[3]) if len(sys.argv)>3 else 1.6;ride=np.ones(N)   # low gain = the limits below touch only the loudest hits, so the dynamics stay alive
# in the pauses too: no 40 ms of effects above (typical voice level - 7.5 dB), full band and phone band
ph=sg.butter(4,[300,8000],'band',fs=SR,output='sos')
def peakcap(ride):
    for flt in (lambda x:x,lambda x:sg.sosfilt(ph,x)):
        vf=flt(v);ref=PAUSE*np.median([np.sqrt(np.mean(vf[int(a*SR):int(b*SR)]**2)) for a,b,*_ in W if b-a>.08])*10**(-6.5/20)
        n=1920;e=np.sqrt(np.convolve(flt(fx.mean(1)*g*ride)**2,np.ones(n)/n,'same'))
        q=np.minimum(1,ref/(e+1e-9));q=-np.array(__import__('scipy.ndimage',fromlist=['x']).maximum_filter1d(-q,2400));ride=ride*np.minimum(q,sm(q,30))
    return ride
# real silences of the voice: the wave may rise and the hit may land
PAUSE=np.ones(N)
for a,b,q in [(4.89,5.2,1.3),(6.99,7.15,1.8),(9.65,10.02,1.5),(11.77,11.96,1.4),(14.14,14.4,1.3),(17.78,18.6,1.7)]:PAUSE[int(a*SR):int(b*SR)]=q
PAUSE=sm(PAUSE,60)
for _ in range(3): ride=peakcap(ride)
for _ in range(40):
    low=0
    for a,b,*_ in W:
        i,k=int(a*SR),max(int(b*SR),int(a*SR)+int(.08*SR))
        q=db(v[i:k])-db(fx[i:k].mean(1)*g*ride[i:k])
        if q<TARGET: ride[max(0,i-900):k+900]*=10**((q-TARGET-.3)/20);low+=1
    ride=np.minimum(ride,sm(ride,45))
    if not low: break
fx=fx*ride[:,None]
d=[db(v[int(a*SR):int(b*SR)])-db(fx[int(a*SR):int(b*SR)].mean(1)*g) for a,b,*_ in W if b-a>.05]
print('margine minimo %.1f dB, mediano %.1f dB'%(min(d),np.median(d)))
m=v[:,None]+fx*g
if len(sys.argv)>2: np.save(sys.argv[2],(fx*g).mean(1).astype(np.float32))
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
