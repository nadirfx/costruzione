# isolate the creator's graphics: his frame minus the raw frame warped with his camera
import subprocess,numpy as np,cv2,json
W,H=1920,1080
def frames(path,vf):
    raw=subprocess.run(['ffmpeg','-v','error','-i',path,'-vf',vf,'-f','rawvideo','-pix_fmt','rgb24','-'],capture_output=True).stdout
    return np.frombuffer(raw,np.uint8).reshape(-1,H,W,3)
HC=json.load(open('his_cam.json'))
R=frames('src.mp4',f'scale={W}:{H}');C=frames('../ref/in/c1.mp4','trim=0:7,setpts=PTS-STARTPTS')
out=[]
for i in range(min(420,len(C))):
    t=i/60;j=min(len(R)-1,int(t*24+1e-6));s,tx,ty=HC[i][1:4]
    g=cv2.warpAffine(R[j],np.array([[s,0,tx*W],[0,s,ty*H]],np.float32),(W,H),flags=cv2.INTER_LINEAR,borderMode=cv2.BORDER_REFLECT).astype(np.int16)
    c=C[i].astype(np.int16);d=c-g
    white=(c.min(2)>170)&(d.min(2)>45)                     # white caption pixels
    green=(c[:,:,1]>150)&(c[:,:,0]<170)&(d[:,:,1]>60)&(c[:,:,1]-c[:,:,0]>60)   # neon keyword core
    rec={'t':round(t,4)}
    for name,m in (('w',white),('g',green)):
        ys,xs=np.where(m)
        if len(xs)>40:
            # rows profile -> separate text lines
            rows=np.where(m.sum(1)>2)[0];bands=[];st=rows[0];pv=rows[0]
            for r in rows[1:]:
                if r-pv>6:bands.append((st,pv));st=r
                pv=r
            bands.append((st,pv))
            B=[]
            for a,b in bands:
                if b-a<6:continue
                mm=m[a:b+1];cs=np.where(mm.sum(0)>0)[0]
                B.append([int(a),int(b),int(cs.min()),int(cs.max()),int(mm.sum()),round(float(c[a:b+1][mm].mean()),1)])
            rec[name]=B
            if name=='g':
                # light sweep: brightest column inside green core (white-ish pixels)
                hi=(c.min(2)>215)&m
                rec['sweep']=int(np.median(np.where(hi)[1])) if hi.sum()>30 else None
                yy,xx=np.where(m);rec['gsharp']=round(float(cv2.Laplacian(C[i][:,:,1],cv2.CV_64F)[m].var()),1)
    out.append(rec)
json.dump(out,open('his_text.json','w'))
print('frames',len(out))
