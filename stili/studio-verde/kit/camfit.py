# estimate the creator's camera (scale + offset) per frame by matching his AE render to the raw footage
import subprocess,numpy as np,cv2,json
def frames(path,w,h,vf=''):
    raw=subprocess.run(['ffmpeg','-v','error','-i',path,'-vf',f'{vf}scale={w}:{h},format=gray','-f','rawvideo','-'],capture_output=True).stdout
    return np.frombuffer(raw,np.uint8).reshape(-1,h,w)
w,h=960,540
R=frames('src.mp4',w,h);C=frames('../ref/in/c1.mp4',w,h,'trim=0:7,')
orb=cv2.ORB_create(3000);bf=cv2.BFMatcher(cv2.NORM_HAMMING,crossCheck=True)
kr=[orb.detectAndCompute(f,None) for f in R]
out=[]
for i,cf in enumerate(C[:420]):
    t=i/60;j=min(len(R)-1,int(t*24+1e-6))
    kc,dc=orb.detectAndCompute(cf,None);kp,dp=kr[j]
    if dc is None or dp is None:out.append(None);continue
    m=bf.match(dp,dc)
    if len(m)<20:out.append(None);continue
    a=np.float32([kp[x.queryIdx].pt for x in m]);b=np.float32([kc[x.trainIdx].pt for x in m])
    M,inl=cv2.estimateAffinePartial2D(a,b,ransacReprojThreshold=3)
    if M is None or inl.sum()<15:out.append(None);continue
    s=float(np.hypot(M[0,0],M[0,1]));out.append([round(t,4),round(s,4),round(float(M[0,2])/w,4),round(float(M[1,2])/h,4),int(inl.sum())])
json.dump(out,open('his_cam.json','w'))
v=[o for o in out if o];print(len(v),'/',len(out))
for o in v[::20]:print(o)
