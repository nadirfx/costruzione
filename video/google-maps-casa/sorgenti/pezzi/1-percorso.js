// "Riportami a casa": one blue dot, one camera, no cuts. Real Rome (OpenStreetMap), real cities of the world (GeoNames).
const S5=u=>u*u*u*(u*(6*u-15)+10),sm=(t,a,b)=>S5(pr(t,a,b)),mix=(a,b,u)=>a+(b-a)*u;
const molla=(t,at,d=.7,k=9)=>{const u=(t-at)/d;return u<=0?0:u>2.5?1:1-Math.exp(-5.2*u)*Math.cos(k*u*.72)};
const BLU='#1A73E8',INK='#17202E',V3=THREE.Vector3;
// smooth curve through keyframes, never overshoots, speed never breaks
function curva(K){const n=K.length,d=[],m=[];for(let i=0;i<n-1;i++)d[i]=(K[i+1][1]-K[i][1])/(K[i+1][0]-K[i][0]);m[0]=d[0];m[n-1]=d[n-2];for(let i=1;i<n-1;i++)m[i]=d[i-1]*d[i]<=0?0:3*(K[i+1][0]-K[i-1][0])/((2*(K[i+1][0]-K[i][0])+K[i][0]-K[i-1][0])/d[i-1]+(K[i+1][0]-K[i][0]+2*(K[i][0]-K[i-1][0]))/d[i]);
  return t=>{if(t<=K[0][0])return K[0][1];if(t>=K[n-1][0])return K[n-1][1];let i=0;while(t>K[i+1][0])i++;const h=K[i+1][0]-K[i][0],u=(t-K[i][0])/h,a=u*u,b=a*u;return(2*b-3*a+1)*K[i][1]+(b-2*a+u)*h*m[i]+(3*a-2*b)*K[i+1][1]+(b-a)*h*m[i+1]}}
// ---- the walk: planned route, wrong turn, new route ----
const cp=f=>{const o=[];for(let i=0;i<f.length;i+=2)o.push([f[i],f[i+1]]);return o},lun=P=>{const L=[0];for(let i=1;i<P.length;i++)L.push(L[i-1]+Math.hypot(P[i][0]-P[i-1][0],P[i][1]-P[i-1][1]));return L};
function passo(P,st,g){const L=lun(P),T=L[L.length-1],n=Math.max(2,Math.round(T/st)),o=[];let j=0;for(let i=0;i<=n;i++){const s=T*i/n;while(j<L.length-2&&L[j+1]<s)j++;const u=(s-L[j])/((L[j+1]-L[j])||1);o.push([mix(P[j][0],P[j+1][0],u),mix(P[j][1],P[j+1][1],u)])}
  if(!g)return o;const r=Math.ceil(g*2.5/st);return o.map((_,i)=>{let a=0,b=0,w=0;const R=Math.min(r,i,o.length-1-i);for(let k=-R;k<=R;k++){const q=Math.exp(-.5*(k*st/g)**2);a+=o[i+k][0]*q;b+=o[i+k][1]*q;w+=q}return[a/w,b/w]})}
const pR1=cp(PERCORSO.R1),pW=cp(PERCORSO.W),pR2=cp(PERCORSO.R2),KD=PERCORSO.k;
{const i=pR1.findIndex((p,j)=>j>0&&Math.hypot(p[0]-pR1[0][0],p[1]-pR1[0][1])>55);pR1.splice(1,i-1);PERCORSO.taglio=i-1}
const KE=KD-PERCORSO.taglio,VIA1=passo(pR1.slice(0,KE+1),3,11),VIA1b=passo(pR1.slice(KE),3,8),VIAW=passo(pW,3,6),VIA2=passo(pR2,3,7);
const CAM=passo(pR1.slice(0,KE+1).concat(pW.slice(1),pR2.slice(1)),3,11),LC=lun(CAM),LT=LC[LC.length-1],S1=lun(VIA1).pop(),S2=S1+lun(VIAW).pop();
const suVia=(P,L,s)=>{s=Math.max(0,Math.min(L[L.length-1],s));let a=0,b=L.length-1;while(b-a>1){const m=a+b>>1;L[m]<=s?a=m:b=m}const u=(s-L[a])/((L[b]-L[a])||1);return[mix(P[a][0],P[b][0],u),mix(P[a][1],P[b][1],u)]};
const DIR=(()=>{const g=70/3,o=CAM.map((p,i)=>{const a=CAM[Math.max(0,i-3)],b=CAM[Math.min(CAM.length-1,i+3)];return Math.atan2(b[0]-a[0],b[1]-a[1])});for(let i=1;i<o.length;i++){while(o[i]-o[i-1]>Math.PI)o[i]-=2*Math.PI;while(o[i]-o[i-1]<-Math.PI)o[i]+=2*Math.PI}
  const f=G=>o.map((_,i)=>{let a=0,w=0;for(let k=-Math.ceil(G*2.5);k<=G*2.5;k++){const j=Math.max(0,Math.min(o.length-1,i+k)),q=Math.exp(-.5*(k/G)**2);a+=o[j]*q;w+=q}return a/w});return{largo:f(g),stretto:f(4)}})();
const dirA=(q,s)=>{const f=cl(s/LT)*(CAM.length-1),i=Math.min(CAM.length-2,f|0);return mix(DIR[q][i],DIR[q][i+1],f-i)};
// ---- times ----
const TW=1.55,T_VIA=5.75,T_ERR=9.62,T_NEW=10.25,T_CASA=12.75,T_SU=13.75,T_PIN=18.55;
const cS=curva([[6.35,0],[7.0,90],[7.8,510],[8.95,1190],[9.55,S1-14],[10.0,S1+92],[10.35,S2-6],[10.7,S2+6],[11.6,S2+210],[12.55,LT-10],[12.95,LT]]);
const cD=curva([[-1,Math.log(760)],[0,Math.log(620)],[1.5,Math.log(470)],[2.9,Math.log(330)],[4.6,Math.log(300)],[6.0,Math.log(900)],[7.5,Math.log(390)],[8.5,Math.log(410)],[9.4,Math.log(290)],[10.3,Math.log(270)],[11.6,Math.log(270)],[12.8,Math.log(215)],[13.8,Math.log(330)],[14.6,Math.log(6e3)],[15.2,Math.log(5e5)],[15.75,Math.log(4.5e6)],[16.6,Math.log(2.9e7)],[18.2,Math.log(3.75e7)],[20,Math.log(3.9e7)]]);
const cP=curva([[-1,.90],[0,.84],[1.5,.46],[2.9,1.02],[4.6,1.04],[6.0,.80],[7.5,1.08],[9.1,1.0],[10.2,.58],[11.6,.60],[12.8,.78],[13.8,.62],[15.0,.04],[15.6,0],[20,0]]);
const cH=curva([[-1,1.02],[0,1.2],[1.5,1.55],[2.9,2.3],[4.6,3.15],[6.4,5.2]]),cY=curva([[0,960],[1.5,960],[2.9,1060],[4.6,1090],[6.1,1290],[9.3,1210],[12.2,1130],[13.6,1080],[15.4,1010],[16.8,1075],[20,1075]]);
const giro=v=>{while(v<3)v+=2*Math.PI;return v};const OFF=giro(DIR.largo[0])-DIR.largo[0];
const dirCam=t=>{const s=cS(t),v=dirA('largo',s)+OFF,a=mix(Math.min(cH(t),9),v,sm(t,5.4,6.9));return mix(a,2*Math.PI,sm(t,13.2,15.2))};
const FOV=34*Math.PI/180;
function stato(t){const s=cS(t),p=suVia(CAM,LC,s);return{s,p,d:Math.exp(cD(t)),pi:cP(t),h:dirCam(t),cy:cY(t)}}
// film time -> story time: one second of hook in front, and sunset takes its time
const TAU=f=>{const u=cl((f-14)/2.6);return f-1-1.3*u*u*(3-2*u)};
let ST=stato(0);const VMAT=new THREE.Matrix4();
function camera3(cam,k,d,near,far){const e=ST,X=e.p[0]*k,Z=-e.p[1]*k,r=d*k,sp=Math.sin(e.pi),c=Math.cos(e.pi),fx=Math.sin(e.h),fz=-Math.cos(e.h);cam.position.set(X-fx*sp*r,c*r,Z-fz*sp*r);cam.up.set(fx*c,sp,fz*c);cam.lookAt(X,0,Z);
  cam.near=near;cam.far=far;cam.fov=FOV*180/Math.PI;cam.aspect=W/H;cam.updateProjectionMatrix();cam.projectionMatrix.elements[9]=-(1-2*e.cy/H)*1;if(JIT){cam.projectionMatrix.elements[8]+=JIT[0]*2/(W*Q);cam.projectionMatrix.elements[9]+=JIT[1]*2/(H*Q)}cam.projectionMatrixInverse.copy(cam.projectionMatrix).invert();cam.updateMatrixWorld()}
let JIT=null;const CK=new THREE.PerspectiveCamera(),CT=new THREE.PerspectiveCamera();
const pro=(X,Y,h=0)=>{const v=new V3(X,h,-Y).project(CK);return[(v.x+1)*W/2,(1-v.y)*H/2,v.z<1]};
