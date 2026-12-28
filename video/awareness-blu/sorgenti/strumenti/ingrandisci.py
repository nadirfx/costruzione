import torch,torch.nn as nn,torch.nn.functional as F,cv2,numpy as np,time,sys,os
class N(nn.Module):
    def __init__(s):
        super().__init__();b=[nn.Conv2d(3,64,3,1,1),nn.PReLU(64)]
        for _ in range(32):b+=[nn.Conv2d(64,64,3,1,1),nn.PReLU(64)]
        b.append(nn.Conv2d(64,48,3,1,1));s.body=nn.ModuleList(b)
    def forward(s,x):
        o=x
        for l in s.body:o=l(o)
        return F.pixel_shuffle(o,4)+F.interpolate(x,scale_factor=4,mode='nearest')
A,B=[torch.load(p,weights_only=True,map_location='cpu')['params'] for p in ('realesr-general-x4v3.pth','realesr-general-wdn-x4v3.pth')]
m=N();m.load_state_dict({k:A[k]*.35+B[k]*.65 for k in A});m.eval().to(memory_format=torch.channels_last)
torch.set_num_threads(4);os.makedirs('hr',exist_ok=True)
X0,X1,Y0,Y1=208,656,64,624
w=np.ones((Y1-Y0,X1-X0),np.float32);w=cv2.copyMakeBorder(w[24:-24,24:-24]*0+1,24,24,24,24,cv2.BORDER_CONSTANT,value=0);w=cv2.resize(cv2.GaussianBlur(w,(0,0),9),None,fx=2,fy=2)[...,None]
def up(f):
    x=torch.from_numpy(f[:,:,::-1].copy()).permute(2,0,1)[None].float()/255;y=m(x.contiguous(memory_format=torch.channels_last))[0].clamp(0,1).permute(1,2,0).numpy()[:,:,::-1]*255
    return cv2.resize(y,(f.shape[1]*2,f.shape[0]*2),interpolation=cv2.INTER_AREA)
O=list(range(84,106))+[i for i in range(457) if not 84<=i<106]
with torch.inference_mode():
    for i in O:
        if os.path.exists(f'hr/{i:04d}.jpg'):continue
        q=cv2.imread(f'matte/{i:04d}.jpg');f=q[:,:720];l=cv2.resize(f,(1440,2560),interpolation=cv2.INTER_LANCZOS4).astype(np.float32);l+=.5*(l-cv2.GaussianBlur(l,(0,0),2.2))
        if 84<=i<106:o=up(f)*.7+l*.3
        else:
            o=l;r=o[Y0*2:Y1*2,X0*2:X1*2];o[Y0*2:Y1*2,X0*2:X1*2]=r*(1-w)+w*(up(f[Y0:Y1,X0:X1])*.7+r*.3)
        a=cv2.resize(q[:,720:],(1440,2560),interpolation=cv2.INTER_CUBIC);cv2.imwrite(f'hr/{i:04d}.jpg',np.hstack([o.clip(0,255).astype(np.uint8),a]),[1,95])
print('fatto')
