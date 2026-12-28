// Scena viva: one engine for Jarvis's live monitor and for the 4K render, so what you see is what you get.
// Scenes are plain objects {t, nome, dir:[x,y], d(t){…draw…}} registered with SCENA(i, obj). Design space 1080×1920.
let W=1080,H=1920,Q=1,D=1;const IM={},HITS=[],TXT=[],SC=[];let x,C,M,LA,LB;
// filmed clip: VF is one frame, left half = picture, right half = cut-out (white = person). FILMATO() draws it, PERSONA() only the person
let CORPO=null,VF=null,_pc=null,_mc=null,_vk=null;
// what stays visible under Instagram's own interface (Reels, 1080×1920); in the lower part the icons take the right side
const ZONA={x0:90,x1:990,y0:270,y1:1500,bassoY:1050,bassoX:930};
const cl=v=>v<0?0:v>1?1:v,pr=(t,a,b)=>cl((t-a)/(b-a)),lerp=(a,b,u)=>a+(b-a)*u;
const eo=u=>1-Math.pow(1-u,3),eo5=u=>1-Math.pow(1-u,5),ei=u=>u*u*u,io=u=>u<.5?4*u*u*u:1-Math.pow(-2*u+2,3)/2;
const rnd=s=>{const v=Math.sin(s*127.1+311.7)*43758.5453;return v-Math.floor(v)};
const SISTEMA='-apple-system,BlinkMacSystemFont,"SF Pro Display",system-ui,sans-serif',FONTI={AN:[400,'AN,Anton,Impact'],SFM:[500,'SFM,'+SISTEMA],SFS:[600,'SFS,'+SISTEMA],SFH:[800,'SFH,'+SISTEMA],SFB:[900,'SFB,'+SISTEMA],SFBI:['italic 900','SFBI,'+SISTEMA],NYI:['italic 400','NYI,ui-serif,"New York",Georgia,serif'],NYH:['italic 800','NYH,ui-serif,"New York",Georgia,serif']};
const F=(f,size)=>{const q=FONTI[f];return q?`${q[0]} ${size}px ${q[1]}`:`${size}px ${f}`};
const REG=new Map();let _ora=null;const _reg=(k,s,a)=>{if(!_ora)return;const q=_ora.i+'|'+k+'|'+s+'|'+a;if(!REG.has(q))REG.set(q,{k,s,a,b:_ora.end,sc:_ora.i})};
const _mk=()=>document.createElement('canvas').getContext('2d');
function MISURA(w){Q=w/W;[C,LA.canvas].forEach(c=>{c.width=Math.round(W*Q);c.height=Math.round(H*Q)})}
function AVVIA(canvas,cfg){C=canvas;M=C.getContext('2d');LA=_mk();W=cfg.W||1080;H=cfg.H||1920;D=cfg.dur;MISURA(cfg.w||W);x=LA}
function SCENA(i,s){s.i=i;SC[i]=s}
function ORDINA(){const L=SC.filter(Boolean).sort((a,b)=>a.t-b.t);SC.length=0;L.forEach(s=>SC.push(s));SC.forEach((s,i)=>{s.end=SC[i+1]?SC[i+1].t:(s.fine||D)});HITS.length=0;SC.forEach(s=>(s.colpi||[]).forEach(h=>HITS.push(h)))}
// remembers where each text lands on the final frame: that is what the Instagram check reads
function _box(s,x0,y0,x1,y1,u){if(u<.85||x.globalAlpha<.5)return;const m=x.getTransform(),P=[[x0,y0],[x1,y0],[x0,y1],[x1,y1]].map(([a,b])=>[(m.a*a+m.c*b+m.e)/Q,(m.b*a+m.d*b+m.f)/Q]);
  TXT.push({s,m:x===M,x0:Math.min(...P.map(p=>p[0])),x1:Math.max(...P.map(p=>p[0])),y0:Math.min(...P.map(p=>p[1])),y1:Math.max(...P.map(p=>p[1]))})}
// real optical centre: from the painted edges, without the trailing letter space
function _w(s,ls){return x.measureText(s).width-(s.length?ls:0)}
function fit(txt,font,size,max,ls){x.font=F(font,size);x.letterSpacing=ls+'px';const w=_w(txt,ls);return w>max?size*max/w:size}
function K(t,txt,y,size,at,o={}){const c=o.c||'#F6F4F1',f=o.f||'AN',ls=o.ls??1,max=o.max||800;if(t<at-.05)return;_reg('kw',txt,at);x.wordSpacing=(o.ws||0)*size+'px';size=fit(txt,f,size,max,ls);x.font=F(f,size);x.letterSpacing=ls+'px';x.textBaseline='alphabetic';x.textAlign='left';
  const w=_w(txt,ls),cx=o.x??W/2,X=cx-w/2,st=o.st??.018,du=o.du||.2,pop=1+.10*Math.exp(-Math.max(0,t-at-.06)*9)*(o.pop??1);
  x.save();x.translate(cx,y);x.scale(pop,pop);x.translate(-cx,-y);
  for(let i=0;i<txt.length;i++){const a=at+i*st,u=pr(t,a,a+du);if(u<=0||txt[i]===' ')continue;const e=eo(u),dx=x.measureText(txt.slice(0,i)).width;x.save();x.globalAlpha*=cl(u*1.7);if(u<1)x.filter=`blur(${(1-e)*16*Q}px)`;
    x.shadowColor=c;x.shadowBlur=(o.glow??26)*Q*(.6+.9*Math.exp(-Math.max(0,t-at)*3));x.fillStyle=c;x.fillText(txt[i],X+dx+(1-e)*36,y+(1-e)*(o.up||0));x.restore()}
  _box(txt,X,y-size*.86,X+w,y+size*.02,pr(t,at,at+du+txt.length*st));x.restore();x.wordSpacing='0px'}
function L(t,txt,y,size,wt,o={}){_reg('l',txt,wt[0]);x.wordSpacing='0px';const ws=txt.split(' '),f=o.f||'SFS',max=o.max||800,ls=o.ls??-.5;size=fit(txt,f,size,max,ls);x.font=F(f,size);x.letterSpacing=ls+'px';x.textAlign='left';x.textBaseline='alphabetic';const w=_w(txt,ls),X0=(o.x??W/2)-w/2;let X=X0;
  ws.forEach((q,i)=>{const a=wt[Math.min(i,wt.length-1)]+(i>=wt.length?(i-wt.length+1)*.06:0),u=pr(t,a-.02,a+.2),e=eo(u);if(u>0){x.save();x.globalAlpha*=cl(u*1.5)*(o.a??1);if(u<1)x.filter=`blur(${(1-e)*9*Q}px)`;x.shadowColor=o.c||'#F6F4F1';x.shadowBlur=(o.glow??12)*Q;x.fillStyle=o.c||'#F6F4F1';x.fillText(q,X,y+(1-e)*22);x.restore()}X+=x.measureText(q+' ').width});
  if((o.a??1)>.5&&t>=wt[wt.length-1])_box(txt,X0,y-size*.75,X0+w,y+size*.2,1)}
function _taglia(){if(_vk===VF)return;_vk=VF;const w=VF.width/2,h=VF.height,mw=Math.min(w,720),mh=Math.round(mw*h/w);_pc=_pc||_mk();_mc=_mc||document.createElement('canvas').getContext('2d',{willReadFrequently:true});
  _mc.canvas.width=mw;_mc.canvas.height=mh;_mc.drawImage(VF,w,0,w,h,0,0,mw,mh);const d=_mc.getImageData(0,0,mw,mh),q=d.data;for(let i=0;i<q.length;i+=4){const v=(q[i]-22)*1.2;q[i+3]=v<0?0:v>255?255:v;}if(CORPO)for(let r=0,a=CORPO[0]*mh,b=CORPO[1]*mh;r<mh;r++){const k=255*Math.min(1,(r-a)/(b-a));if(k>0)for(let c=0,i=r*mw*4+3;c<mw;c++,i+=4)if(q[i]<k)q[i]=k}_mc.putImageData(d,0,0);
  _pc.canvas.width=w;_pc.canvas.height=h;_pc.globalCompositeOperation='source-over';_pc.drawImage(VF,0,0,w,h,0,0,w,h);_pc.globalCompositeOperation='destination-in';_pc.imageSmoothingQuality='high';_pc.drawImage(_mc.canvas,0,0,w,h)}
function FILMATO(){if(VF){x.imageSmoothingQuality='high';x.drawImage(VF,0,0,VF.width/2,VF.height,0,0,W,H)}}
function PERSONA(){if(VF){_taglia();x.imageSmoothingQuality='high';x.drawImage(_pc.canvas,0,0,W,H)}}
const PUSH={amp:.035};
const push=t=>{let z=0;for(const h of HITS)if(t>h-.04&&t<h+1.1)z=Math.max(z,eo(pr(t,h-.04,h+.2))*(1-io(pr(t,h+.32,h+1.0))));return 1+PUSH.amp*z};
const TR=.17; // half of a scene move: the speed is the same on both sides of the cut
function _layer(s,t){x=LA;x.setTransform(Q,0,0,Q,0,0);x.globalAlpha=1;x.globalCompositeOperation='source-over';x.filter='none';x.shadowBlur=0;x.shadowColor='transparent';x.setLineDash([]);x.fillStyle='#050506';x.fillRect(0,0,W,H);x.save();
  _ora=s;try{s.d(t);s.err=null}catch(e){s.err=String(e.message||e)}
  x.restore();LA.setTransform(Q,0,0,Q,0,0)}
function seek(t){TXT.length=0;if(!SC.length){M.setTransform(1,0,0,1,0,0);M.fillStyle='#050506';M.fillRect(0,0,C.width,C.height);return}
  let i=SC.findIndex(s=>t<s.end);if(i<0)i=SC.length-1;const s=SC[i],n=SC[i+1];let dx=0,dy=0,sc=1,v=0,dir=[0,0];const kx=W*.574,ky=H*.469;
  const cut=q=>q&&q.tipo==='taglio';const out=n&&!cut(n)&&t>s.end-TR?pr(t,s.end-TR,s.end):0,inn=i>0&&!cut(s)&&t<s.t+TR*1.9?1-pr(t,s.t,s.t+TR*1.9):0;
  const zo=q=>q&&q.tipo==='zoom';if(out>0&&zo(n)){const u=out*out*out;sc=1+.95*u;v=3*out*out/TR}else if(inn>0&&zo(s)){const u=inn*inn*inn;sc=1-.46*u;v=3*inn*inn/(TR*1.9)}else if(out>0){dir=n.dir||[1,0];const u=out*out*out;dx=-dir[0]*u*kx;dy=-dir[1]*u*ky;v=3*out*out/TR;sc=1+.10*u}
  else if(inn>0){dir=s.dir||[1,0];const u=inn*inn*inn;dx=dir[0]*u*kx;dy=dir[1]*u*ky;v=3*inn*inn/(TR*1.9);sc=1+.10*u}
  if(s.mov){_layer(s,t);const e=1/240,mv=q=>s.mov(Math.max(s.t,Math.min(s.end-1e-4,q))),a=mv(t-e),b=mv(t+e),m=mv(t);/* the blur never looks across the cut */M.setTransform(1,0,0,1,0,0);M.globalAlpha=1;M.fillStyle='#050506';M.fillRect(0,0,C.width,C.height);
    const spd=Math.abs(b.z-a.z)/m.z*700+Math.hypot((b.dx||0)-(a.dx||0),(b.dy||0)-(a.dy||0)),N=Math.max(1,Math.min(s.sfoca||16,Math.round(spd*.9)));
    for(let k=0;k<N;k++){const u=N>1?k/(N-1)-.5:0,q=N>1?mv(t+u/110):m,cx=q.cx??W/2,cy=q.cy??H/2;M.globalAlpha=1/(k+1);M.setTransform(q.z,0,0,q.z,(cx*(1-q.z)+(q.dx||0))*Q,(cy*(1-q.z)+(q.dy||0))*Q);M.imageSmoothingQuality='high';M.drawImage(LA.canvas,0,0);const l=cx*(1-q.z)+(q.dx||0),o=cy*(1-q.z)+(q.dy||0),sx=l>0?-1:l+W*q.z<W?1:0,sy=o>0?-1:o+H*q.z<H?1:0;if(s.striscia&&sy>0)M.drawImage(LA.canvas,0,C.height-3,C.width,3,0,C.height-1,C.width,C.height);else for(const [a,b] of [[sx,0],[0,sy],[sx,sy]]){if(!a&&!b||(sx&&sy&&0))continue;M.save();if(a){M.translate(a<0?0:2*C.width,0);M.scale(-1,1)}if(b){M.translate(0,b<0?0:2*C.height);M.scale(1,-1)}M.drawImage(LA.canvas,0,0);M.restore()}}
    M.setTransform(Q,0,0,Q,0,0);M.globalAlpha=1;if(s.sopra){x=M;_ora=s;M.save();s.sopra(t);M.restore();x=LA}
    const cx=m.cx??W/2,cy=m.cy??H/2,fz=spd<1.5;for(const b of TXT){if(!b.m){b.x0=cx+(b.x0-cx)*m.z+(m.dx||0);b.x1=cx+(b.x1-cx)*m.z+(m.dx||0);b.y0=cy+(b.y0-cy)*m.z+(m.dy||0);b.y1=cy+(b.y1-cy)*m.z+(m.dy||0)}
      b.fuori=(b.m||fz)&&b.y1>0&&b.y0<H&&(b.x0<ZONA.x0-2||b.x1>ZONA.x1+2||b.y0<ZONA.y0-2||b.y1>ZONA.y1+2||(b.y1>ZONA.bassoY&&b.x1>ZONA.bassoX+2))}
    return s}
  _layer(s,t);M.setTransform(1,0,0,1,0,0);M.globalAlpha=1;M.fillStyle='#050506';M.fillRect(0,0,C.width,C.height);
  const p=s.mov||s.fermo?1:push(t)*sc*(1+Math.min(.05,.013*(t-s.t))),NS=v>1?10:1;
  for(let k=0;k<NS;k++){const o=NS>1?(k/(NS-1)-.5)*v*.011:0,Z=dir[0]||dir[1]?p:p*(1+o*.75),X=dx-dir[0]*o*kx,Y=dy-dir[1]*o*ky;M.globalAlpha=1/(k+1);M.setTransform(Z,0,0,Z,C.width/2*(1-Z)+X*Q,C.height*.47*(1-Z)+Y*Q);M.drawImage(LA.canvas,0,0);
    if(Z<.999)for(const [a,b] of [[-1,0],[1,0],[0,-1],[0,1],[-1,-1],[1,-1],[-1,1],[1,1]]){M.save();if(a){M.translate(a<0?0:2*C.width,0);M.scale(-1,1)}if(b){M.translate(0,b<0?0:2*C.height);M.scale(1,-1)}M.drawImage(LA.canvas,0,0);M.restore()}
    if(Math.abs(X)+Math.abs(Y)>1&&s.striscia){const cw=C.width,ch=C.height,L=LA.canvas;/* no mirrored faces: the edge pixels are stretched like a real whip pan */if(dir[0])X>0?M.drawImage(L,0,0,3,ch,-cw,0,cw+1,ch):M.drawImage(L,cw-3,0,3,ch,cw-1,0,cw,ch);else Y>0?M.drawImage(L,0,0,cw,3,0,-ch,cw,ch+1):M.drawImage(L,0,ch-3,cw,3,0,ch-1,cw,ch)}
    else if(Math.abs(X)+Math.abs(Y)>1){M.save();if(dir[0]){M.translate(X>0?0:2*C.width,0);M.scale(-1,1)}else{M.translate(0,Y>0?0:2*C.height);M.scale(1,-1)}M.drawImage(LA.canvas,0,0);M.restore()}}
  M.setTransform(Q,0,0,Q,0,0);M.globalAlpha=1;const g=M.createRadialGradient(W/2,H*.47,W*.57,W/2,H/2,H*.656);g.addColorStop(0,'rgba(0,0,0,0)');g.addColorStop(1,`rgba(0,0,0,${s.vig??.5})`);M.fillStyle=g;M.fillRect(0,0,W,H);
  const fermo=!out&&!inn;for(const b of TXT){b.x0=W/2+(b.x0-W/2)*p;b.x1=W/2+(b.x1-W/2)*p;b.y0=H*.47+(b.y0-H*.47)*p;b.y1=H*.47+(b.y1-H*.47)*p;
    b.fuori=fermo&&b.y1>0&&b.y0<H&&(b.x0<ZONA.x0-2||b.x1>ZONA.x1+2||b.y0<ZONA.y0-2||b.y1>ZONA.y1+2||(b.y1>ZONA.bassoY&&b.x1>ZONA.bassoX+2))}
  return s}
const SCENE_INFO=()=>SC.map(s=>({t:s.t,end:s.end,nome:s.nome||'',err:s.err||null}));
