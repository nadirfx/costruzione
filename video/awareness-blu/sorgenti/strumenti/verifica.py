# last gate on the finished file: python3 verifica.py video.mp4 [w h fps frames] — anything wrong = not delivered
import subprocess,sys,json,re
f=sys.argv[1];W,H,FPS,N=[int(v) for v in (sys.argv[2:6] or [2160,3840,60,0])]
s=json.loads(subprocess.run(['ffprobe','-v','error','-select_streams','v','-show_streams','-of','json',f],capture_output=True,text=True).stdout)['streams'][0]
e=subprocess.run(['ffmpeg','-hide_banner','-nostats','-i',f,'-vn','-af','ebur128=peak=true','-f','null','-'],capture_output=True,text=True).stderr
I=float(re.findall(r'I:\s+(-?[\d.]+) LUFS',e)[-1]);P=float(re.findall(r'Peak:\s+(-?[\d.]+)',e)[-1])
R=[('risoluzione',f"{s['width']}x{s['height']}",(s['width'],s['height'])==(W,H)),('fps',s['r_frame_rate'],s['r_frame_rate']==f'{FPS}/1'),('fotogrammi',s['nb_frames'],not N or int(s['nb_frames'])==N),('colore',str(s.get('color_space'))+' '+str(s.get('color_range')),s.get('color_space')=='bt709' and s.get('color_range')=='tv'),('volume',I,abs(I+14)<.6),('picco',P,P<=-1)]
for n,v,ok in R:print('OK ' if ok else 'NO ',n,v)
sys.exit(not all(r[2] for r in R))
