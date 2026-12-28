# 24 fps film stored at 25 (one doubled frame a second): drop the doubles, real in-between frames at 60 fps, never across a camera cut, slow motion at the end
# fluido.py <in> <out> <worker> <workers> <jpeg-size-divider>
import cv2,numpy as np,sys,os,bisect
src,dst,k,K=sys.argv[1],sys.argv[2],int(sys.argv[3]),int(sys.argv[4]);cv2.setNumThreads(1);os.makedirs(dst,exist_ok=True)
DUP={1,25,49,74,98,123,147,171,196,220,245,269,293,318,342,367,391,416,440};CUT=[4,132,180,254,300,450];OFF=.16;N=round(18.6*60)
U=[i for i in range(4,450) if i not in DUP];n0=sum(d<4 for d in DUP);T=[(i-sum(d<i for d in DUP)-(4-n0))/23.976 for i in U]
seg=lambda i:sum(i>=c for c in CUT);D=cv2.DISOpticalFlow_create(cv2.DISOPTICAL_FLOW_PRESET_MEDIUM);D.setFinestScale(0);C={}
def rd(u):
    if u not in C:
        if len(C)>2:C.pop(min(C))
        C[u]=cv2.imread(f'{src}/{U[u]:04d}.jpg')
    return C[u]
def warp(im,F,W,H):
    y,x=np.mgrid[0:H,0:W].astype(np.float32);return cv2.remap(im,x+F[...,0],y+F[...,1],cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE)
last=None
for i in range(N*k//K,N*(k+1)//K):
    t0=i/60;q=t0 if t0<17.6 else 17.6+.2*(1-(1-(t0-17.6))**2);u=max(0,bisect.bisect_right(T,q+1e-6)-1);v=min(u+1,len(U)-1);t=(q-T[u])/(T[v]-T[u]) if v>u else 0
    # the picture changes exactly on the cut
    for c in CUT[1:-1]:
        w=U.index(min(z for z in U if z>=c));cu=c/25-OFF
        if q>=cu-1e-6 and u<w and u>=w-2:u,v,t=w,w,0
        elif q<cu and u>=w and u<w+2:u,v,t=w-1,w-1,0
    o=f'{dst}/{i:04d}.jpg'
    if t<.02 or v==u or seg(U[u])!=seg(U[v]):cv2.imwrite(o,rd(u),[1,94]);continue
    A,B=rd(u),rd(v);w=A.shape[1]//2;h=A.shape[0];g=w/720
    if last!=u:
        a,b=[cv2.resize(cv2.cvtColor(m[:,:w],cv2.COLOR_BGR2GRAY),(720,1280),interpolation=cv2.INTER_AREA) for m in (A,B)];f01,f10=[cv2.GaussianBlur(f,(0,0),2.5) for f in (D.calc(a,b,None),D.calc(b,a,None))];last=u
    f0=-(1-t)*t*f01+t*t*f10;f1=(1-t)**2*f01-t*(1-t)*f10
    if g!=1:f0,f1=[cv2.resize(f,(w,h),interpolation=cv2.INTER_LINEAR)*g for f in (f0,f1)]
    a0,a1=warp(A[:,:w],f0,w,h),warp(B[:,:w],f1,w,h);d=cv2.GaussianBlur(np.abs(a0.astype(np.float32)-a1).max(2),(0,0),3*g);z=np.clip((d-10)/22,0,1)
    W1=(t*(1-z)+z*(t>.5))[...,None].astype(np.float32);mx=lambda p,r:np.clip(p*(1-W1)+r*W1+.5,0,255).astype(np.uint8)
    cv2.imwrite(o,np.hstack([mx(a0,a1),mx(warp(A[:,w:],f0,w,h),warp(B[:,w:],f1,w,h))]),[1,94])
print('fatto',k)
