// ---- the 3D world ----
THREE.ColorManagement.enabled=false;
let RE=null,ROMA=null,TER=null,GLC=null;const U={uR:{value:0},uS:{value:new THREE.Vector2()},uN:{value:0},uFog:{value:1},uSky:{value:new THREE.Color('#E4EEF9')},uAl:{value:1},uT:{value:0},uC:{value:0},uCam:{value:new V3()},uSh:{value:null}};
const GL0=`uniform float uR,uN,uFog,uAl,uT,uC;uniform vec2 uS;uniform vec3 uSky,uCam;
float h1(vec2 p){return fract(sin(dot(p,vec2(127.1,311.7)))*43758.5453);}
vec3 sera(vec3 c,vec3 b){float a=min(uN*2.,1.),z=max(uN*2.-1.,0.);return mix(mix(c,c*vec3(.47,.49,.66)+b*.5,a),b,z);}
vec4 fine(vec3 c,vec3 w){float o=uR-distance(w.xz,uS),v=smoothstep(-4.,70.,o),D=distance(w,uCam);
 vec3 nero=vec3(.014,.022,.042);c=mix(nero,c,v);
 float a=uR<2600.?1.-smoothstep(1500.,2600.,uR):0.;float f=exp(-pow(abs(o-4.)/26.,1.2));c+=vec3(.20,.50,1.)*f*1.25*a+vec3(.05,.16,.42)*exp(-max(o,0.)/150.)*step(0.,o)*a;
 float fg=1.-exp(-pow(D/1750.,2.4));vec3 sk=mix(uSky,vec3(.035,.055,.11),uN);c=mix(c,mix(nero,sk,v),fg*uFog);
 float al=1.-smoothstep(1250.,1650.,distance(w.xz,vec2(-620.,-420.)))*(1.-uFog);return vec4(c,al*uAl);}`;
function terreno(){ // one mesh, painted from the back to the front
  const P=[],D=[],N=[],I=[];let n=0;const col=c=>{const q=new THREE.Color(c);return[q.r*255,q.g*255,q.b*255]};
  const poli=(f,d,m)=>{const p=[];for(let i=0;i<f.length;i+=2)p.push(new THREE.Vector2(f[i],f[i+1]));if(THREE.ShapeUtils.isClockWise(p))p.reverse();const T=THREE.ShapeUtils.triangulateShape(p,[]);p.forEach(q=>{P.push(q.x,0,-q.y);D.push(...d);N.push(...m)});T.forEach(q=>I.push(n+q[0],n+q[1],n+q[2]));n+=p.length};
  const strada=(f,w,d,m)=>{const r=w/2;for(let i=0;i<f.length-2;i+=2){const a=f[i],b=f[i+1],c=f[i+2],e=f[i+3],l=Math.hypot(c-a,e-b)||1,u=-(e-b)/l*r,v=(c-a)/l*r;for(const q of[[a+u,b+v],[a-u,b-v],[c-u,e-v],[c+u,e+v]]){P.push(q[0],0,-q[1]);D.push(...d);N.push(...m)}I.push(n,n+1,n+2,n,n+2,n+3);n+=4}
    const g=w>5?12:6;for(let i=0;i<f.length;i+=2){P.push(f[i],0,-f[i+1]);D.push(...d);N.push(...m);for(let k=0;k<g;k++){const a=k/g*6.2832;P.push(f[i]+Math.cos(a)*r,0,-f[i+1]-Math.sin(a)*r);D.push(...d);N.push(...m);I.push(n,n+1+k,n+1+(k+1)%g)}n+=g+1}};
  poli([-60000,-60000,60000,-60000,60000,60000,-60000,60000],col('#ECEFF4'),col('#0A1122'));
  const dm=v=>v.map(q=>q/10);for(const[k,f]of CITTA.A)if(!k)poli(dm(f),col('#BFE5C2'),col('#0B1B26'));for(const[k,f]of CITTA.A)if(k)poli(dm(f),col('#8CC7F2'),col('#07162E'));
  const vic=f=>{for(const p of CAM)if((p[0]-f[0])**2+(p[1]-f[1])**2<420*420)return 1;return Math.hypot(f[0],f[1])<420};
  const SS=CITTA.S.map(s=>[s[0],s[1],dm(s[2])]);
  for(const[w,b,f]of SS)if(w<0&&f.length>5)poli(f,col('#F8FAFC'),col('#152038'));
  for(const[w,b,f]of SS)if(w>0&&w<4&&vic(f))strada(f,w,col('#FBFCFE'),col('#1A2744'));
  for(const[w,b,f]of SS)if(w>4)strada(f,w+1.8,col(b?'#E9C983':'#D3D9E3'),col(b?'#3B2E22':'#152038'));
  for(const[w,b,f]of SS)if(w>4&&!b)strada(f,w,col('#FFFFFF'),col('#33425F'));
  for(const[w,b,f]of SS)if(b)strada(f,w,col('#FFE29B'),col('#FFBE6B'));
  const g=new THREE.BufferGeometry();g.setAttribute('position',new THREE.Float32BufferAttribute(P,3));g.setAttribute('aD',new THREE.Uint8BufferAttribute(D,3,true));g.setAttribute('aN',new THREE.Uint8BufferAttribute(N,3,true));g.setIndex(I);
  const m=new THREE.ShaderMaterial({uniforms:U,transparent:true,depthTest:false,depthWrite:false,side:2,vertexShader:`attribute vec3 aD,aN;varying vec3 vD,vN,vW;void main(){vD=aD;vN=aN;vW=position;gl_Position=projectionMatrix*viewMatrix*vec4(position,1.);}`,
    fragmentShader:GL0+`uniform sampler2D uSh;varying vec3 vD,vN,vW;void main(){vec2 u=(vW.xz-vec2(-2300.,-2100.))/3400.;vec2 s=u.x>0.&&u.x<1.&&u.y>0.&&u.y<1.?texture2D(uSh,u).rg:vec2(0.);float g=smoothstep(20.,220.,uR-distance(vW.xz,uS));
      vec3 c=sera(vD*mix(vec3(1.),vec3(.60,.67,.82),s.r*.86*g)*(1.-.22*s.g*g),vN);gl_FragColor=fine(c,vW);}`});
  const M=new THREE.Mesh(g,m);M.frustumCulled=false;M.renderOrder=0;return M}
function ombre(){ // soft shadows and contact shade, painted once
  const N=6144,E=3400,k=N/E,X=v=>(v+2300)*k,Y=v=>(-v+2100)*k,a=document.createElement('canvas').getContext('2d'),b=document.createElement('canvas').getContext('2d');a.canvas.width=a.canvas.height=b.canvas.width=b.canvas.height=N;
  a.fillStyle='#000';a.fillRect(0,0,N,N);b.fillStyle='#000';b.fillRect(0,0,N,N);a.fillStyle='#f00';const sx=.62,sy=.70;
  const om=(f,h)=>{const n=f.length;a.beginPath();for(let i=0;i<n;i+=2){const x0=f[i],y0=f[i+1],x1=f[(i+2)%n],y1=f[(i+3)%n],P=[[x0,y0],[x1,y1],[x1+sx*h,y1+sy*h],[x0+sx*h,y0+sy*h]],A=(x1-x0)*sy*h-(y1-y0)*sx*h;(A>0?P:P.reverse()).forEach((p,j)=>j?a.lineTo(X(p[0]),Y(p[1])):a.moveTo(X(p[0]),Y(p[1])));a.closePath()}a.fill();a.beginPath();for(let i=0;i<n;i+=2)a[i?'lineTo':'moveTo'](X(f[i]+sx*h),Y(f[i+1]+sy*h));a.fill();b.beginPath();for(let i=0;i<n;i+=2)b[i?'lineTo':'moveTo'](X(f[i]),Y(f[i+1]));b.fill()};
  b.fillStyle='#0f0';for(const[h,o]of CITTA.B)om(o.map(v=>v/10),h);om(ELL(94,78,60),40);
  const c=document.createElement('canvas').getContext('2d');c.canvas.width=c.canvas.height=N;c.filter='blur(1.6px)';c.drawImage(a.canvas,0,0);c.globalCompositeOperation='lighter';c.filter='blur(11px)';c.drawImage(b.canvas,0,0);const t=new THREE.CanvasTexture(c.canvas);t.flipY=false;t.anisotropy=8;t.minFilter=THREE.LinearMipmapLinearFilter;return t}
// the amphitheatre: true size (188 x 156 m, 48 m high), standing on its real footprint
const CO=[7,6],CA=-.42,ELL=(a,b,n)=>{const o=[];for(let i=0;i<n;i++){const u=i/n*6.28318,X=Math.cos(u)*a,Y=Math.sin(u)*b;o.push(CO[0]+X*Math.cos(CA)-Y*Math.sin(CA),CO[1]+X*Math.sin(CA)+Y*Math.cos(CA))}return o};
function palazzi(){const P=[],N=[],C=[],A=[],I=[];let n=0;const v=(x0,y,z,nx,ny,nz,cx,cz,e,k,r)=>{P.push(x0,y,z);N.push(nx,ny,nz);C.push(cx,cz);A.push(e,k,r);n++};
  const muro=(a,b,h0,h1,cx,cz,e0,k,r,h1b)=>{const l=Math.hypot(b[0]-a[0],b[1]-a[1]);if(l<.05)return e0;const nx=(b[1]-a[1])/l,nz=(b[0]-a[0])/l;const i=n;v(a[0],h0,-a[1],nx,0,nz,cx,cz,e0,k,r);v(b[0],h0,-b[1],nx,0,nz,cx,cz,e0+l,k,r);v(b[0],h1b??h1,-b[1],nx,0,nz,cx,cz,e0+l,k,r);v(a[0],h1,-a[1],nx,0,nz,cx,cz,e0,k,r);I.push(i,i+1,i+2,i,i+2,i+3);return e0+l};
  let best=1e9,casa=-1;const fin=CAM[CAM.length-1];CITTA.B.forEach(([h,o],j)=>{let a=0,b=0;for(let i=0;i<o.length;i+=2){a+=o[i];b+=o[i+1]}a/=o.length*5;b/=o.length*5;const d=Math.hypot(a-fin[0],b-fin[1]);if(d<best&&o.length>7){best=d;casa=j}});
  CITTA.B.forEach(([h,o,H0],j)=>{const V2=f=>{const p=[];for(let i=0;i<f.length;i+=2)p.push(new THREE.Vector2(f[i]/10,f[i+1]/10));return p};const p=V2(o),hs=H0.map(V2);if(THREE.ShapeUtils.isClockWise(p))p.reverse();hs.forEach(q=>{if(!THREE.ShapeUtils.isClockWise(q))q.reverse()});let cx=0,cz=0;p.forEach(q=>{cx+=q.x;cz-=q.y});cx/=p.length;cz/=p.length;const r=rnd(j*1.7),k=j===casa?2:0;if(k){CASA.p=[cx,-cz];CASA.h=h}
    for(const q of[p,...hs]){let e=0;for(let i=0;i<q.length;i++){const a=q[i],b=q[(i+1)%q.length];e=muro([a.x,a.y],[b.x,b.y],0,h,cx,cz,e,k,r)}}
    const T=THREE.ShapeUtils.triangulateShape(p,hs),i0=n;for(const q of[p,...hs])for(const a of q)v(a.x,h,-a.y,0,1,0,cx,cz,0,k,r);T.forEach(t=>I.push(i0+t[0],i0+t[1],i0+t[2]))});
  // amphitheatre rings
  const M=160,cx=CO[0],cz=-CO[1],an=(a,b,h,hf,k)=>{const o=ELL(a,b,M),i=ELL(a-4,b-4,M);let e=0,e2=0;for(let q=0;q<M;q++){const s=(q+1)%M,g=hf(q/M),g2=hf(s/M);if(g<1&&g2<1)continue;const a0=[o[q*2],o[q*2+1]],b0=[o[s*2],o[s*2+1]],a1=[i[q*2],i[q*2+1]],b1=[i[s*2],i[s*2+1]];e=muro(a0,b0,0,g,cx,cz,e,k,.5,g2);e2=muro(b1,a1,0,g2,cx,cz,e2,k,.5,g);const i0=n;v(a0[0],g,-a0[1],0,1,0,cx,cz,0,3,.5);v(b0[0],g2,-b0[1],0,1,0,cx,cz,0,3,.5);v(b1[0],g2,-b1[1],0,1,0,cx,cz,0,3,.5);v(a1[0],g,-a1[1],0,1,0,cx,cz,0,3,.5);I.push(i0,i0+1,i0+2,i0,i0+2,i0+3)}};
  const alto=u=>{const g=(u-.02+1)%1,s=sm(g,.0,.035)*(1-sm(g,.52,.555));return s<.03?0:48*Math.min(1,Math.round(s*5)/5)};an(94,78,48,alto,1);an(83,67,32,()=>31,1);
  const gr=[[79,63,29],[66,50,20],[65,49,17],[55,37,11],[54,36,8],[43,26,4.5]];for(let g=0;g<5;g++){const a=ELL(gr[g][0],gr[g][1],M),b=ELL(gr[g+1][0],gr[g+1][1],M);for(let q=0;q<M;q++){const s=(q+1)%M,i0=n,nx=-(a[q*2]-CO[0])/90*.6,nz=(a[q*2+1]-CO[1])/90*.6;v(a[q*2],gr[g][2],-a[q*2+1],nx,.8,nz,cx,cz,q*3.4,4,.5);v(a[s*2],gr[g][2],-a[s*2+1],nx,.8,nz,cx,cz,(q+1)*3.4,4,.5);v(b[s*2],gr[g+1][2],-b[s*2+1],nx,.8,nz,cx,cz,(q+1)*3.4,4,.5);v(b[q*2],gr[g+1][2],-b[q*2+1],nx,.8,nz,cx,cz,q*3.4,4,.5);I.push(i0,i0+1,i0+2,i0,i0+2,i0+3)}}
  {const a=ELL(43,26,M),i0=n;v(cx,1,cz,0,1,0,cx,cz,0,3,.5);for(let q=0;q<M;q++)v(a[q*2],1,-a[q*2+1],0,1,0,cx,cz,0,3,.5);for(let q=0;q<M;q++)I.push(i0,i0+1+q,i0+1+(q+1)%M)}
  const g=new THREE.BufferGeometry();g.setAttribute('position',new THREE.Float32BufferAttribute(P,3));g.setAttribute('normal',new THREE.Float32BufferAttribute(N,3));g.setAttribute('aC',new THREE.Float32BufferAttribute(C,2));g.setAttribute('aA',new THREE.Float32BufferAttribute(A,3));g.setIndex(I);
  const m=new THREE.ShaderMaterial({uniforms:U,transparent:true,side:2,vertexShader:`uniform float uR;uniform vec2 uS;attribute vec2 aC;attribute vec3 aA;varying vec3 vN,vW,vA;varying float vY;void main(){float u=max(uR-distance(aC,uS)-4.,0.)/190.;float g=u>2.6?1.:1.-exp(-4.6*u)*cos(6.8*u);vec3 p=position;vY=p.y;p.y*=g;vN=normal;vA=aA;vW=p;gl_Position=projectionMatrix*viewMatrix*vec4(p,1.);}`,
    fragmentShader:GL0+`varying vec3 vN,vW,vA;varying float vY;void main(){vec3 n=normalize(vN);float k=floor(vA.y+.5),l=dot(n,normalize(vec3(-.62,.62,.48)));vec3 c,b;
      bool an=k==1.||k==3.||k==4.;if(n.y>.5){c=mix(vec3(.945,.955,.975),vec3(.905,.92,.95),vA.z);b=vec3(.055,.080,.145)+.012*vA.z;if(an){c=vec3(.96,.90,.79);b=vec3(.30,.20,.10);if(k==4.){float r=fract(vY/1.5);c*=.86+.14*smoothstep(.0,.35,r)*(.6+.4*l);}}}
      else{float s=.5+.5*l;c=mix(vec3(.66,.71,.80),vec3(.90,.92,.96),smoothstep(.12,.95,s));if(an)c=mix(vec3(.74,.62,.48),vec3(.98,.90,.76),smoothstep(.1,.95,s));b=vec3(.050,.072,.135)*(.8+.5*s);
        float per=k==1.?6.7:3.3,al=k==1.?10.5:3.5;vec2 q=vec2(vA.x/per,vY/al),w=fwidth(q);float nit=1.-smoothstep(.22,.55,max(w.x,w.y));vec2 f=fract(q);float m;
        if(k==1.){float ax=(f.x-.5)*per,ay=(f.y-.12)*al;float corpo=step(abs(ax),1.9)*step(0.,ay)*step(ay,5.2),cima=step(length(vec2(ax,ay-5.2)),1.9)*step(5.2,ay);m=max(corpo,cima)*step(vY,31.5)+step(31.5,vY)*step(abs(ax),.7)*step(abs(vY-40.),1.1);c=mix(c,vec3(.40,.31,.24),m*.92*nit+.25*(1.-nit));b=mix(vec3(.42,.27,.13),vec3(1.,.66,.28),m);c*=1.-.12*step(.94,f.y)*nit;}
        else{m=smoothstep(.27-w.x,.27+w.x,f.x)*smoothstep(.73+w.x,.73-w.x,f.x)*smoothstep(.28-w.y,.28+w.y,f.y)*smoothstep(.78+w.y,.78-w.y,f.y);c=mix(c,c*vec3(.74,.80,.90),mix(.2,m,nit)*.75);float acc=step(.52,h1(floor(q)+floor(vA.z*97.)));vec3 luce=mix(vec3(1.,.72,.36),vec3(1.,.86,.62),h1(floor(q)*1.7));b+=luce*mix(.16,m*acc,nit)*1.05;}
        c*=.80+.20*smoothstep(0.,11.,vY);}
      if(k==2.){vec3 z=n.y>.5?vec3(.36,.62,1.):mix(vec3(.07,.33,.80),vec3(.20,.52,.98),.5+.5*l);c=mix(c,z,uC);b=mix(b,z,uC);}
      gl_FragColor=fine(sera(c,b),vW);}`});
  const q=new THREE.Mesh(g,m);q.frustumCulled=false;q.renderOrder=3;return q}
const CASA={p:[0,0],h:15};
function alberi(){const L=[],dentro=(f,X,Y)=>{let c=0;for(let i=0,j=f.length-2;i<f.length;j=i,i+=2)if(f[i+1]>Y!==f[j+1]>Y&&X<(f[j]-f[i])*(Y-f[i+1])/(f[j+1]-f[i+1])+f[i])c=!c;return c};let s=1;
  for(const[k,f0]of CITTA.A){if(k)continue;const f=f0.map(v=>v/10);let a=1e9,b=-1e9,c=1e9,d=-1e9;for(let i=0;i<f.length;i+=2){a=Math.min(a,f[i]);b=Math.max(b,f[i]);c=Math.min(c,f[i+1]);d=Math.max(d,f[i+1])}if(b<-1900||a>900||d<-900||c>1700)continue;const n=Math.min(260,(b-a)*(d-c)/130);for(let i=0;i<n;i++){const X=mix(a,b,rnd(s++)),Y=mix(c,d,rnd(s++));if(dentro(f,X,Y))L.push(X,-Y,2.4+2.8*rnd(s++),rnd(s++))}}
  const o=new THREE.IcosahedronGeometry(1,3),g=new THREE.InstancedBufferGeometry();g.index=o.index;g.setAttribute('position',o.attributes.position);g.setAttribute('aI',new THREE.InstancedBufferAttribute(new Float32Array(L),4));g.instanceCount=L.length/4;
  const m=new THREE.ShaderMaterial({uniforms:U,transparent:true,vertexShader:`uniform float uR;uniform vec2 uS;attribute vec4 aI;varying vec3 vN,vW;varying float vR;void main(){float u=max(uR-distance(aI.xy,uS)-40.,0.)/170.;float g=u>2.6?1.:1.-exp(-4.6*u)*cos(7.5*u);vN=normalize(position);vR=aI.w;vec3 p=position*aI.z*vec3(1.,1.15,1.)*(1.+.13*sin(position.x*5.+aI.w*30.)*sin(position.y*6.+position.z*4.));vW=vec3(aI.x,aI.z*1.35*g,aI.y)+p*g;gl_Position=projectionMatrix*viewMatrix*vec4(vW,1.);}`,
    fragmentShader:GL0+`varying vec3 vN,vW;varying float vR;void main(){float l=dot(normalize(vN),normalize(vec3(-.62,.62,.48)));vec3 c=mix(vec3(.28,.55,.38),vec3(.62,.86,.56),smoothstep(-.5,.95,l))*(.92+.16*vR);gl_FragColor=fine(sera(c,vec3(.03,.075,.085)*(1.+.5*l)),vW);}`});
  const q=new THREE.Mesh(g,m);q.frustumCulled=false;q.renderOrder=3;return q}
// the route: a ribbon on the ground; seen through the buildings, softly
function nastro(P){const L=lun(P),v=[],s=[],l=[],I=[];P.forEach((p,i)=>{const a=P[Math.max(0,i-1)],b=P[Math.min(P.length-1,i+1)],d=Math.hypot(b[0]-a[0],b[1]-a[1])||1,nx=-(b[1]-a[1])/d,ny=(b[0]-a[0])/d;for(const k of[1,-1]){v.push(p[0],.3,-p[1]);s.push(nx*k,-ny*k,k);l.push(L[i])}if(i){const n=i*2;I.push(n-2,n-1,n,n-1,n+1,n)}});
  const g=new THREE.BufferGeometry();g.setAttribute('position',new THREE.Float32BufferAttribute(v,3));g.setAttribute('aS',new THREE.Float32BufferAttribute(s,3));g.setAttribute('aL',new THREE.Float32BufferAttribute(l,1));g.setIndex(I);
  const u={...U,uA:{value:0},uB:{value:0},uW:{value:5},uCol:{value:new THREE.Color(BLU)},uO:{value:1}},G=new THREE.Group();G.u=u;G.T=L[L.length-1];
  for(const[w,mod,dt]of[[3.0,0,false],[1,1,false],[1,2,true]]){const m=new THREE.ShaderMaterial({uniforms:u,transparent:true,side:2,depthTest:dt,depthWrite:false,vertexShader:`uniform float uW;attribute vec3 aS;attribute float aL;varying float vK,vL;varying vec3 vW;void main(){vK=aS.z;vL=aL;vW=position+vec3(aS.x,0.,aS.y)*uW*${w.toFixed(1)};gl_Position=projectionMatrix*viewMatrix*vec4(vW,1.);}`,
      fragmentShader:`uniform float uA,uB,uW,uO,uT,uN;uniform vec3 uCol;varying float vK,vL;varying vec3 vW;void main(){if(vL<uA||vL>uB)discard;float a=uO,k=abs(vK),testa=exp(-(uB-vL)/(uW*9.));vec3 c;${mod===0?'a*=pow(1.-k,2.2)*(.42+.4*testa);c=mix(uCol,vec3(.35,.62,1.),testa*.6);':`float f=fwidth(k)*1.2;a*=${mod===1?'.42':'1.'}*(1.-smoothstep(1.-f,1.,k));c=mix(uCol,uCol*vec3(.35,.62,.80),smoothstep(.72-f,.72+f,k));c=mix(c,vec3(.80,.91,1.),(1.-smoothstep(.0,.62,k))*max(testa,.75*exp(-pow(mod(vL-uT*420.,260.)/26.,2.))));`}gl_FragColor=vec4(c,a);}`});const q=new THREE.Mesh(g,m);q.frustumCulled=false;q.renderOrder=mod===2?5:mod===0?1:4;G.add(q)}return G}
