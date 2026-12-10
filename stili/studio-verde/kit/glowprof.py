# radial profile of the light around the white caption letters: graphics layer = render minus raw warped with the camera
import subprocess,numpy as np,cv2,json,sys
W,H=1920,1080;HC=json.load(open('his_cam.json'))
def fr(path,t,trim=''):
    raw=subprocess.run(['ffmpeg','-v','error','-ss',str(t),'-i',path,'-frames:v','1','-vf',f'scale={W}:{H}','-f','rawvideo','-pix_fmt','rgb24','-'],capture_output=True).stdout
    return np.frombuffer(raw,np.uint8).reshape(H,W,3).astype(np.float32)
def rawf(t):
    j=min(167,int(t*24+1e-6))
    raw=subprocess.run(['ffmpeg','-v','error','-i','src.mp4','-vf',f'select=eq(n\\,{j}),scale={W}:{H}','-frames:v','1','-f','rawvideo','-pix_fmt','rgb24','-'],capture_output=True).stdout
    i=int(round(t*60));s,tx,ty=HC[i][1:4]
    f=np.frombuffer(raw,np.uint8).reshape(H,W,3)
    return cv2.warpAffine(f,np.array([[s,0,tx*W],[0,s,ty*H]],np.float32),(W,H),flags=cv2.INTER_LINEAR,borderMode=cv2.BORDER_REFLECT).astype(np.float32)
def prof(path,t,box):
    c=fr(path,t);g=rawf(t);y0,y1,x0,x1=box
    d=(c-g)[y0:y1,x0:x1].mean(2);cc=c[y0:y1,x0:x1]
    core=(cc.min(2)>200).astype(np.uint8)
    dist=cv2.distanceTransform(1-core,cv2.DIST_L2,5)
    out=[]
    for r0,r1 in [(1,3),(3,6),(6,10),(10,15),(15,22),(22,32),(32,45)]:
        m=(dist>=r0)&(dist<r1);out.append(round(float(d[m].mean()),1))
    return out
box=(270,360,420,880)    # "di imparare" region at t=1.0
print('dist bands px: 1-3,3-6,6-10,10-15,15-22,22-32,32-45')
print('HIS ',prof('../ref/in/c1.mp4',1.0,box))
print('MINE',prof('lezione-studio-verde-4k.mp4',1.0,box))
box2=(285,375,1080,1600)  # "che ti apre" at t=4.6
print('HIS ',prof('../ref/in/c1.mp4',4.6,box2))
print('MINE',prof('lezione-studio-verde-4k.mp4',4.6,box2))
