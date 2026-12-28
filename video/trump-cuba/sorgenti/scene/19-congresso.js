{t:39.18,nome:'Senza il Congresso',colpi:[40.35],tipo:'zoom',d(t){ // Capitol print, light sweeps, zoom continues
  const u=t-39.18;cover(IM.capitol,1.02+u*.05,0,40);x.fillStyle='rgba(25,0,4,.34)';x.fillRect(0,0,W,H);shade(.9,.94,.05);
  x.save();x.globalCompositeOperation='screen';const X=lerp(-500,1500,io(pr(t,39.2,40.9))),g=x.createLinearGradient(X-260,0,X+260,120);g.addColorStop(0,'rgba(255,255,255,0)');g.addColorStop(.5,'rgba(255,255,255,.22)');g.addColorStop(1,'rgba(255,255,255,0)');x.fillStyle=g;x.fillRect(0,0,W,H);x.restore();
  P(t,'senza l\'approvazione del',440,78,[39.27,39.59,40.20]);G(t,'Congresso',620,216,40.33,{c:'#fff',st:.016})}}
