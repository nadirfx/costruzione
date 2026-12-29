{t:16.62,nome:'Insider information: il muro esplode',fine:18.6,tipo:'taglio',vig:.45,
 mov(t){const B=17.26;if(t<B)return{z:zoom(t)+.10*ei(pr(t,16.62,B)),cx:540,cy:330,dx:6*pr(t,16.8,B)*Math.sin(t*90),dy:5*pr(t,16.8,B)*Math.cos(t*77)};return camera(t)},
 d(t){const B=17.26,u=t-B;
  if(u>=0)stanza(t,{fx:1,luce:.6+.4*Math.exp(-u*2.5),dietro(){
    raggi(t,B,560,470);const r=u*.6;
    anello(560,470,400,1,0,-1.9+r,-1.9+r+R2*.8*eo5(pr(t,B,B+.6)),9,.95);
    anello(560,470,480,1,0,1-r,1-r+R2*.42*eo5(pr(t,B,B+.7)),4,.7);
    onda(t,B,560,560,1500,1,40);onda(t,B+.12,560,560,1200,1,16)}});
  else{x.fillStyle='#050204';x.fillRect(-200,-200,1500,2400)}
  muro(b=>{if(u<0)return{a:1};const a=Math.atan2(b.y-900,b.x-540),v=900+1500*b.s;return{a:cl(1.25-u*1.5),dx:Math.cos(a)*v*u,dy:Math.sin(a)*v*u+500*u*u,z:1+u*(1.5+4*b.s),rot:(b.s-.5)*7*u}},540,900,.36+.5*pr(t,16.7,B),420);
  if(u<0){luce(540,900,800,.6*pr(t,16.75,B));crepe(eo(pr(t,16.72,B)));const k=x.createLinearGradient(0,860,0,1200);k.addColorStop(0,'rgba(6,1,3,0)');k.addColorStop(.4,'rgba(6,1,3,.93)');k.addColorStop(1,'rgba(6,1,3,.9)');x.fillStyle=k;x.fillRect(-100,860,1300,1200)}
  lampo(t,B,.6)
 },
 sopra(t){
  T(t,'you get this',1485,76,[16.10,16.32,16.52],{via:17.14});
  KW(t,'insider',1240,180,16.78,{glow:1.1});
  KW(t,'information',1405,160,17.26,{glow:1.2})
 }}