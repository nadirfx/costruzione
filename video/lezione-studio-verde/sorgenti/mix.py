import numpy as np,wave,subprocess,os
SR=48000;X='/tmp/claude-0/-home-user-costruzione/f8f5e66a-bca6-52b8-a8d5-01ec917fceb6/scratchpad/amz/sfx/'
v=np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i','src.mp4','-ar',str(SR),'-ac','2','-f','f32le','-'],capture_output=True).stdout,np.float32).reshape(-1,2).copy()
N=len(v);S=np.zeros((N,2),np.float32)
def rd(n):
    w=wave.open(X+n+'.wav');a=np.frombuffer(w.readframes(w.getnframes()),np.int16).astype(np.float32)/32768;a=a.reshape(-1,w.getnchannels()).mean(1)
    if w.getframerate()!=SR:a=np.interp(np.arange(0,len(a),w.getframerate()/SR),np.arange(len(a)),a)
    return a/(np.abs(a).max()+1e-6)
def add(t,n,g,dur=None,pan=0):
    a=rd(n)
    if dur:a=a[:int(dur*SR)];a*=np.minimum(1,(len(a)-np.arange(len(a)))/(SR*.02))
    i=int(t*SR);a=a[:N-i];gl=10**((g+8)/20);S[i:i+len(a),0]+=a*gl*(1-max(0,pan));S[i:i+len(a),1]+=a*gl*(1+min(0,pan))
add(.52,'whoosh_airy_1',-30,dur=.45)                          # first punch-in
add(1.22,'whoosh_airy_3',-27,dur=.4,pan=-.3);add(1.32,'thump_soft_1',-29)   # ABILITÀ
add(2.36,'whoosh_airy_4',-28,dur=.4,pan=-.3);add(2.44,'tick_glass_2',-33)  # super ricercata
add(3.72,'whoosh_stick_2',-31,dur=.25)                        # cut to side angle
add(4.98,'whoosh_heavy_1',-27,dur=.45,pan=.3);add(5.36,'thump_soft_2',-30)  # OPPORTUNITÀ slides in
add(5.60,'whoosh_low_1',-31,dur=.5)                           # cut + pull back
mix=v+S;pk=np.abs(mix).max();mix=mix/max(1,pk/0.95)
# level check: sfx vs voice
vr=np.sqrt((v**2).mean());sr_=np.sqrt((S**2).mean());print('voice vs sfx dB',round(20*np.log10(vr/sr_),1))
w=wave.open('mix.wav','wb');w.setnchannels(2);w.setsampwidth(2);w.setframerate(SR);w.writeframes((mix*32767).astype(np.int16).tobytes());w.close()
