import numpy as np,wave,subprocess,json
def rd(p):
    w=wave.open(p);return np.frombuffer(w.readframes(w.getnframes()),np.int16).astype(np.float32)/32768
def ff(*a): subprocess.run(['ffmpeg','-v','error','-y',*a],check=True)
SR=48000
# 1) repair clipping, rumble, low noise
ff('-i','raw.wav','-af','adeclip=window=55:overlap=75:threshold=10,highpass=f=70:poles=2,afftdn=nr=8:nf=-58:tn=1','-ar',str(SR),'a1.wav')
x=rd('a1.wav')
# 2) shorten only long silences (>0.60 s) to 0.42 s, cutting in the middle of the silence, 15 ms crossfade; words are never touched
n=480;r=20*np.log10(np.sqrt(np.mean(x[:len(x)//n*n].reshape(-1,n)**2,1))+1e-9);q=r<-42
sil=[];i=0
while i<len(q):
    if q[i]:
        j=i
        while j<len(q) and q[j]: j+=1
        sil.append((i/100,j/100));i=j
    else:i+=1
cut=[]
for a,b in sil:
    if a<0.05: cut.append((0,max(0,b-.10)));continue
    if b>=len(q)/100-.02: cut.append((a+.55,len(x)/SR));continue
    if b-a>0.45: m=(a+b)/2;d=(b-a-.34)/2;cut.append((m-d,m+d))
print('silenzi lunghi',[(round(a,2),round(b-a,2)) for a,b in sil if b-a>.45],'tolti %.2f s'%sum(b-a for a,b in cut))
out=x[:max(int(cut[0][0]*SR),int(.015*SR))]*(0 if cut[0][0]==0 else 1) if cut else x;F=int(.015*SR)
for k,(a,b) in enumerate(cut):
    e=cut[k+1][0] if k+1<len(cut) else len(x)/SR
    s=x[int(b*SR):int(e*SR)]
    if len(s)<F: continue
    w=np.linspace(0,1,F);out=np.concatenate([out[:-F],out[-F:]*(1-w)+s[:F]*w,s[F:]])
wv=wave.open('a2.wav','wb');wv.setnchannels(1);wv.setsampwidth(2);wv.setframerate(SR);wv.writeframes((out.clip(-1,1)*32767).astype('<i2').tobytes());wv.close()
json.dump(cut,open('cuts.json','w'))
# 3) tone and level: less mud, more presence and air, de-ess, two gentle compressors, limiter
ff('-i','a2.wav','-af',"equalizer=f=290:t=q:w=0.9:g=-5,equalizer=f=480:t=q:w=1.2:g=-2.5,equalizer=f=120:t=q:w=1:g=1.5,equalizer=f=2800:t=q:w=0.9:g=3.5,highshelf=f=8500:g=-3.5,deesser=i=0.35:m=0.5:f=0.5,"
 "acompressor=threshold=-26dB:ratio=1.8:attack=15:release=200:makeup=1,dynaudnorm=f=500:g=15:m=2:p=0.7,acompressor=threshold=-12dB:ratio=2:attack=5:release=90",'-ar',str(SR),'a3.wav')
import re
j=subprocess.run(['ffmpeg','-hide_banner','-nostats','-i','a3.wav','-af','loudnorm=I=-14:TP=-1.5:LRA=9:print_format=json','-f','null','-'],capture_output=True,text=True).stderr
d=json.loads(j[j.rindex('{'):j.rindex('}')+1])
ff('-i','a3.wav','-af',f"loudnorm=I=-14:TP=-1.5:LRA=9:measured_I={d['input_i']}:measured_TP={d['input_tp']}:measured_LRA={d['input_lra']}:measured_thresh={d['input_thresh']}:offset={d['target_offset']}:linear=false",'-ar',str(SR),'voce.wav')
def rep(p):
    y=rd(p);S=np.abs(np.fft.rfft(y*np.hanning(len(y))))**2;f=np.fft.rfftfreq(len(y),1/SR);b=lambda a,c:10*np.log10(S[(f>=a)&(f<c)].sum()/S.sum())
    e=subprocess.run(['ffmpeg','-hide_banner','-nostats','-i',p,'-af','ebur128=peak=true','-f','null','-'],capture_output=True,text=True).stderr
    rr=20*np.log10(np.sqrt(np.mean(y[:len(y)//n*n].reshape(-1,n)**2,1))+1e-9);sp=rr[rr>np.percentile(rr,90)-25]
    print(p,'%.1fs'%(len(y)/SR),'I',re.findall(r'I:\s+(-?[\d.]+)',e)[-1],'LRA',re.findall(r'LRA:\s+([\d.]+)',e)[-1],'TP',re.findall(r'Peak:\s+(-?[\d.]+)',e)[-1],'| 200-500 %.1f  2-5k %.1f  8-12k %.1f'%(b(200,500),b(2000,5000),b(8000,12000)),'fondo %.1f'%np.percentile(rr,7),'distorti',int((np.abs(y)>.995).sum()))
rep('raw.wav');rep('voce.wav')
