{t:24.02,nome:'Il blocco del petrolio',colpi:[24.87,25.31],dir:[-1,0],d(t){ // refinery, then a barrier slams across it
  const u=t-24.02;cover(IM.oil,1.12+u*.06,20-u*26,60,.01);x.fillStyle='rgba(30,0,4,.30)';x.fillRect(0,0,W,H);shade(.86,.9,.10);const k=eo5(pr(t,24.84,25.12)),[a,b]=scossa(t,25.05,14);x.translate(a,b);
  x.save();x.translate(540,1190);x.rotate(-.07);const w=1500*k;x.beginPath();x.rect(-750,-75,w,150);x.clip();x.fillStyle=RED;x.fillRect(-750,-75,1500,150);x.fillStyle='#fff';for(let i=-1;i<18;i++){x.beginPath();const X=-750+i*100+(t*40%100);x.moveTo(X,75);x.lineTo(X+50,75);x.lineTo(X+110,-75);x.lineTo(X+60,-75);x.fill()}x.restore();
  P(t,'Poi il blocco del',560,84,[24.13,24.73,24.87,25.17]);G(t,'petrolio',760,240,25.29,{st:.016,glow:50})}}
