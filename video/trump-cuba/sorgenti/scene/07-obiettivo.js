{t:10.92,nome:'L\'obiettivo',colpi:[11.0,13.66,13.95],tipo:'zoom',d(t){ // the depots, a reticle locks on, drones rise
  pelle(t,.8,540,1000,.35+.5*pr(t,13.6,14));const g=pr(t,10.9,11.7),k=t-10.92;x.save();x.translate(540,1010);x.rotate(-.02+k*.012);x.scale(1+k*.035,1+k*.035);x.translate(-540,-1010);factory(t,1000,1.02,{grow:g,hot:13.05});
    for(let i=0;i<6;i++){const a=13.62+i*.09,u=pr(t,a,a+1.25);if(u<=0)continue;const e=eo(u),X=540+(i-2.5)*lerp(40,150,e),Y=lerp(1010,800+Math.abs(i-2.5)*52,e)+Math.sin(t*5+i)*8;drone(X,Y,1.0*e,(i-2.5)*.07,'#fff',cl(u*4))}x.restore();
  const R=eo5(pr(t,11.0,11.7));if(t<13.9)reticle(540,960,lerp(760,330,R)+Math.sin(t*4)*6,R*(1-pr(t,13.6,13.9)),t*.5);
  const m=io(pr(t,12.74,13.0));x.save();x.globalAlpha=1-m;G(t,'L\'obiettivo',480,168,10.96,{c:'#fff',st:.018});P(t,'secondo gli americani',590,70,[11.80,12.22,12.30]);x.restore();
  P(t,'una fabbrica di',410,82,[12.90,13.09,13.51]);G(t,'droni d\'attacco',566,180,13.64,{st:.02,glow:60})}}
