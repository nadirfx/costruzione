// "Studio rosso": the green-studio look (SF Pro, Black Italic keywords, glow, light sweep) in the red of his rim light, with him cut out for real depth
const ROS='#FF2B32',BIA='#FFF8F6',R2=Math.PI*2;
const glowW=(b,a)=>{x.shadowColor=`rgba(255,255,255,${a})`;x.shadowBlur=b*Q},spento=()=>{x.shadowColor='transparent';x.shadowBlur=0};
const esce=(t,o)=>o.via?1-pr(t,o.via,o.via+(o.dv||.12)):1;
// spoken line: letter by letter inside each word, sharp, white outer glow; turns grey when it is old
function T(t,txt,y,size,wt,o={}){const a=esce(t,o);if(a<=0||t<wt[0]-.03)return;_reg('l',txt,wt[0]);const ws=txt.split(' '),ls=-size*.022;size=fit(txt,'SFS',size,o.max||745,ls);x.save();x.font=F('SFS',size);x.letterSpacing=ls+'px';x.textAlign='left';x.textBaseline='alphabetic';
  const w=_w(txt,ls),X0=(o.x??540)-w/2+lerp(-9,9,cl((t-wt[0])/1.6)),g=o.gr?eo(pr(t,o.gr,o.gr+.25)):0;let X=X0;x.globalAlpha*=a;const c=`rgb(${lerp(247,150,g)},${lerp(249,160,g)},${lerp(255,182,g)})`;
  ws.forEach((q,i)=>{const at=wt[Math.min(i,wt.length-1)],st=Math.min(.03,.13/q.length);let k=X;for(let j=0;j<q.length;j++){const u=pr(t,at+j*st-.02,at+j*st+.05);const nx=X+x.measureText(q.slice(0,j+1)).width;if(u>0){x.save();x.globalAlpha*=u*(1-.35*g);x.fillStyle=c;glowW(46*(1-g*.7),.8);x.fillText(q[j],k,y+(1-u)*8);glowW(20,.3);x.fillText(q[j],k,y+(1-u)*8);x.restore()}k=nx}X+=x.measureText(q+' ').width});
  if(t>=wt[wt.length-1]+.05&&a>.6)_box(txt,X0,y-size*.75,X0+w,y+size*.2,1);x.restore()}
// keyword: out of focus -> sharp in .3 s, three layers of red glow, white light sweep that slows down and dies half way
let _k=null;
function KW(t,txt,y,size,at,o={}){const a=esce(t,o);if(a<=0||t<at-.02)return;_reg('kw',txt,at);const c=o.c||ROS,ls=-size*.03;size=fit(txt,'SFBI',size,o.max||745,ls);x.font=F('SFBI',size);x.letterSpacing=ls+'px';const w=_w(txt,ls),pd=size*.25,cw=w+pd*2,ch=size*1.5,q=Math.min(Q*(o.q||1),2.4);
  _k=_k||_mk();const k=_k;k.canvas.width=Math.ceil(cw*q);k.canvas.height=Math.ceil(ch*q);k.setTransform(q,0,0,q,0,0);k.font=F('SFBI',size);k.letterSpacing=ls+'px';k.textBaseline='alphabetic';k.fillStyle=c;k.fillText(txt,pd,size*1.08);
  const s=pr(t,at+.16,at+.66);if(s>0&&s<1&&!o.nolight){const p=pd-w*.08+w*.66*eo(s),l=size*.34,al=.98*Math.min(1,s*6)*(1-Math.pow(s,2.4));k.globalCompositeOperation='source-atop';const g=k.createLinearGradient(p-l,0,p+l,size*.25);g.addColorStop(0,'rgba(255,255,255,0)');g.addColorStop(.5,`rgba(255,255,255,${al})`);g.addColorStop(1,'rgba(255,255,255,0)');k.fillStyle=g;k.fillRect(0,0,cw,ch);k.globalCompositeOperation='source-over'}
  const u=pr(t,at,at+.3),e=eo(u),X=(o.x??540)-w/2+lerp(-26,12,eo(cl((t-at)/1.5)))+(1-e)*-26,Y=y-size*1.08,al=cl(u*1.9)*a,bl=(1-e)*20;x.save();x.globalAlpha*=al;x.imageSmoothingQuality='high';if(bl>.3)x.filter=`blur(${bl*Q}px)`;
  const im=()=>x.drawImage(k.canvas,X-pd,Y,cw,ch),gl=o.glow??1;x.shadowColor=c;for(const [b,h] of [[95,.75],[38,.7],[13,.55]]){if(gl<=0)break;x.save();x.globalAlpha*=h*gl;x.shadowBlur=b*Q*(.8+.5*Math.exp(-Math.max(0,t-at)*4));im();x.restore()}spento();im();x.restore();
  _box(txt,X,y-size*.76,X+w,y+size*.2,u*a)}
function luce(X,Y,r,a,c='255,43,50'){x.save();x.globalCompositeOperation='screen';const g=x.createRadialGradient(X,Y,r*.05,X,Y,r);g.addColorStop(0,`rgba(${c},${a})`);g.addColorStop(.45,`rgba(${c},${a*.38})`);g.addColorStop(1,`rgba(${c},0)`);x.fillStyle=g;x.fillRect(X-r,Y-r,2*r,2*r);x.restore()}
function polvere(t,n,k,a,dy=0){x.save();x.globalCompositeOperation='screen';for(let i=0;i<n;i++){const z=.35+rnd(i+k)*.9,X=((rnd(i*3+k)*1180+t*16*z)%1180)-50,Y=(((rnd(i*7+k)*2000-t*34*z+dy*z*.5)%2000)+2000)%2000-40,r=(1.3+z*2.4)*(k>5?1.6:1);if(k>5&&Math.abs(X-560)<330&&Y<900)continue;x.globalAlpha=a*(.35+.65*Math.abs(Math.sin(t*1.3+i)));x.fillStyle=i%3?'#ff8a7a':'#fff';x.beginPath();x.arc(X,Y,r,0,7);x.fill()}x.restore()}
function anello(X,Y,r,k,rot,a0,a1,lw,a,c=ROS){if(a1<=a0||a<=0)return;x.save();x.translate(X,Y);x.rotate(rot);x.globalAlpha*=a;x.lineCap='round';x.strokeStyle=c;x.shadowColor=c;for(const [b,w,h] of [[60,lw*1.6,.5],[22,lw,1]]){x.save();x.globalAlpha*=h;x.shadowBlur=b*Q;x.lineWidth=w;x.beginPath();x.ellipse(0,0,r,r*k,0,a0,a1);x.stroke();x.restore()}x.lineWidth=lw*.35;x.strokeStyle='#ffeae6';x.beginPath();x.ellipse(0,0,r,r*k,0,a0,a1);x.stroke();x.restore()}
function raggi(t,at,X,Y){const u=t-at;if(u<0)return;x.save();x.globalCompositeOperation='screen';for(let i=0;i<54;i++){const a=rnd(i)*R2,v=.5+rnd(i+4)*.9,p=((u*v*.9+rnd(i+2)*.8*(u>.5?1:u*2))%1.1),r0=260+p*1100,l=(120+260*rnd(i+8))*(.4+p)*(1+1.6*Math.exp(-u*4));x.globalAlpha=cl(p*4)*cl((1.1-p)*3)*(.35+.65*Math.exp(-u*1.6));x.strokeStyle=i%4?ROS:'#ffeae6';x.lineWidth=2+4*rnd(i+6)*(.5+p);x.beginPath();x.moveTo(X+Math.cos(a)*r0,Y+Math.sin(a)*r0);x.lineTo(X+Math.cos(a)*(r0+l),Y+Math.sin(a)*(r0+l));x.stroke()}x.restore()}
function onda(t,at,X,Y,r=1300,d=.9,lw=26){const u=pr(t,at,at+d);if(u<=0||u>=1)return;const e=eo(u);anello(X,Y,120+r*e,1,0,0,R2,lw*(1-u)+1,1-u)}
const lampo=(t,at,a=.55)=>{const u=t-at;if(u>=0&&u<.4){x.fillStyle=`rgba(255,214,205,${a*Math.exp(-u*14)})`;x.fillRect(0,0,W,H)}};

// ===== the camera: one null for the whole film. Before every camera change it leaves, after the change it arrives at the same speed =====
const TAGLI=[[5.12,-1],[7.04,1],[10.0,-1],[11.84,1]],AMP=92;
const passo=t=>{let d=0;for(const [c,v] of TAGLI){const a=pr(t,c-.26,c),b=pr(t,c,c+.42);if(a>0&&a<1)d+=v*AMP*a*a*a;else if(t>=c&&b<1)d-=v*AMP*1.62*Math.pow(1-b,3)*.617}return d};
// pushes: in on every strong word, out to come back
const SPINTE=[[2.16,.05,.9],[3.80,.09,1.25],[9.05,.07,.8],[11.17,.06,.6],[15.24,.05,.55],[17.26,.07,1.4]];
const zoom=t=>{let z=1.17+.045*io(pr(t,0,5.1));for(const [a,k,d] of SPINTE)z+=k*eo(pr(t,a-.12,a+.3))*(1-io(pr(t,a+d*.75,a+d*.75+.6)));return z};
const camera=t=>({z:zoom(t),cx:540,cy:330,dx:passo(t),dy:0});
// words live nearer than him: they feel the same move, a little stronger
const segue=(t,f)=>{x.save();x.translate(passo(t)*1.25,0);f();x.restore()};
// his footage; fx = the room goes dark and red behind him, "dietro" is really behind, "davanti" really in front
function stanza(t,o={}){const fx=cl(o.fx??0);FILMATO();if(fx>0){x.save();x.globalAlpha*=fx;const g=x.createLinearGradient(0,0,0,H);g.addColorStop(0,'#10060d');g.addColorStop(.6,'#0a0410');g.addColorStop(1,'#060208');x.fillStyle=g;x.fillRect(-100,-100,1300,2200);luce(o.lx??620,o.ly??560,900,(o.luce??.5));luce(100,1300,760,.22,'70,40,190');polvere(t,46,1,.6);if(o.dietro)o.dietro();x.restore();x.save();x.shadowColor=`rgba(255,43,50,${.65*fx})`;x.shadowBlur=60*Q;PERSONA();x.restore();if(o.davanti){x.save();x.globalAlpha*=fx;o.davanti();x.restore()}polvere(t,14,9,.5*fx)}
  const g=x.createLinearGradient(0,860,0,1700);g.addColorStop(0,'rgba(8,3,8,0)');g.addColorStop(.45,'rgba(8,3,8,.50)');g.addColorStop(1,'rgba(8,3,8,.72)');x.fillStyle=g;x.fillRect(-100,-100,W+200,H+200)}
