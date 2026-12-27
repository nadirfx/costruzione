# camera (punch-ins / pull-back) on the 4K footage + text overlay -> raw video piped to ffmpeg
import subprocess,numpy as np,cv2,sys,json
HC=np.array(json.load(open('his_cam.json')),dtype=float)
# light smoothing (3-frame median) except across the two cuts
from scipy.signal import medfilt
for k in (1,2,3):HC[:,k]=medfilt(HC[:,k],3)
from PIL import Image
W,H,FPS=3840,2160,60;N=420
c1,c2=3.792,5.667
def eo(u):u=min(1,max(0,u));return 1-(1-u)**3
def p(t,a,b):return min(1,max(0,(t-a)/(b-a)))
def cam(t):
    if t<c1:   # shot A: wide front, already pushed in; punch at the first phrase and on the keywords
        s=1.10+0.08*eo(p(t,.55,.9))+0.035*eo(p(t,1.30,1.55))+0.03*eo(p(t,2.42,2.65))+0.025*p(t,0,c1);ax,ay=.47,.33
    elif t<c2: # shot B: side angle, slow push + punch on OPPORTUNITÀ
        s=1.12+0.05*p(t,c1,c2)+0.06*eo(p(t,5.08,5.35));ax,ay=.40,.32
    else:      # shot C: pull back
        s=1.22-0.17*eo(p(t,c2,c2+.85));ax,ay=.5,.4
    return s,ax,ay
rd=subprocess.Popen(['ffmpeg','-v','error','-i','src.mp4','-f','rawvideo','-pix_fmt','rgb24','-'],stdout=subprocess.PIPE)
wr=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r',str(FPS),'-i','-','-i','audio_norm.wav','-map','0:v','-map','1:a','-c:v','libx264','-preset','slow','-crf','14','-vf','scale=out_color_matrix=bt709:out_range=tv','-pix_fmt','yuv420p','-color_range','tv','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-profile:v','high','-c:a','aac','-b:a','320k','-movflags','+faststart','-shortest','lezione-studio-verde-4k.mp4'],stdin=subprocess.PIPE)
cur=-1;f=None
for i in range(N):
    need=min(167,int(i/FPS*24+1e-6))
    while cur<need:
        buf=rd.stdout.read(W*H*3)
        if len(buf)<W*H*3:break
        f=np.frombuffer(buf,np.uint8).reshape(H,W,3);cur+=1
    t=i/FPS;s,tx,ty=HC[min(i,len(HC)-1),1:4]
    M=np.array([[s,0,tx*W],[0,s,ty*H]],np.float32)
    g=cv2.warpAffine(f,M,(W,H),flags=cv2.INTER_CUBIC,borderMode=cv2.BORDER_REFLECT)
    ov=np.asarray(Image.open(f'ov/{i:04d}.png').convert('RGBA')).astype(np.float32)
    a=ov[:,:,3:4]/255.0;out=(g.astype(np.float32)*(1-a)+ov[:,:,:3]*a).clip(0,255).astype(np.uint8)
    wr.stdin.write(out.tobytes())
wr.stdin.close();wr.wait();print('ok')
