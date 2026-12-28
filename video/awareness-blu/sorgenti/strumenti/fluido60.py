# removes the duplicated frames (25 fps footage stored at 30) and rebuilds real in-between frames at 60 fps with two-way optical flow
import cv2,numpy as np,sys,os,time
S='/tmp/claude-0/s/169527417461/scratchpad/blu/';src,dst,k,K,big=sys.argv[1],sys.argv[2],int(sys.argv[3]),int(sys.argv[4]),int(sys.argv[5])
cv2.setNumThreads(1);import json,bisect;U,T=json.load(open(S+'tempi.json'));D=cv2.DISOpticalFlow_create(cv2.DISOPTICAL_FLOW_PRESET_MEDIUM);D.setFinestScale(0)
sm=lambda u:cv2.imread(S+f'matte/{U[u]:04d}.jpg');cache={}
def rd(u):
    p=S+f'{src}/{U[u]:04d}.jpg'
    while not os.path.exists(p) or time.time()-os.path.getmtime(p)<.8:time.sleep(1)
    if u not in cache:
        if len(cache)>2:cache.pop(min(cache))
        cache[u]=cv2.imread(p)
    return cache[u]
def warp(im,F,W,H):
    y,x=np.mgrid[0:H,0:W].astype(np.float32);return cv2.remap(im,x+F[...,0],y+F[...,1],cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE)
last=None
for i in range(954*k//K,954*(k+1)//K):
    o=S+f'{dst}/{i:04d}.jpg'
    if os.path.exists(o):continue
    q=min(i/60+1e-6,T[-1]);u=max(0,bisect.bisect_right(T,q)-1);t=(q-T[u])/(T[u+1]-T[u]) if u+1<len(U) else 0
    if t<.02 or u+1>=len(U):cv2.imwrite(o+'.jpg',rd(u),[1,94]);os.replace(o+'.jpg',o);continue
    if last!=u:
        a,b=[cv2.cvtColor(sm(v)[:,:720],cv2.COLOR_BGR2GRAY) for v in (u,u+1)];f01=D.calc(a,b,None);f10=D.calc(b,a,None);f01,f10=[cv2.GaussianBlur(f,(0,0),2.5) for f in (f01,f10)];last=u
    f0=-(1-t)*t*f01+t*t*f10;f1=(1-t)**2*f01-t*(1-t)*f10;A,B=rd(u),rd(u+1);w=A.shape[1]//2;h=A.shape[0];g=w/720
    if g!=1:f0,f1=[cv2.resize(f,(w,h),interpolation=cv2.INTER_LINEAR)*g for f in (f0,f1)]
    a0,a1=warp(A[:,:w],f0,w,h),warp(B[:,:w],f1,w,h);d=cv2.GaussianBlur(np.abs(a0.astype(np.float32)-a1).max(2),(0,0),3*g);z=np.clip((d-10)/22,0,1)
    W1=(t*(1-z)+z*(t>.5))[...,None].astype(np.float32);mx=lambda p,r:np.clip(p*(1-W1)+r*W1+.5,0,255).astype(np.uint8)
    cv2.imwrite(o+'.jpg',np.hstack([mx(a0,a1),mx(warp(A[:,w:],f0,w,h),warp(B[:,w:],f1,w,h))]),[1,94]);os.replace(o+'.jpg',o)
print('fatto',k)
