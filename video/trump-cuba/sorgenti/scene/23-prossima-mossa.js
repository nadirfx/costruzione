{t:45.9,nome:'La prossima mossa',colpi:[47.72,48.64],tipo:'zoom',d(t){ // chess: the white king steps back, the red pawn moves
  pelle(t,.9,540,1000,.2+.8*pr(t,48.5,48.8));const z=1+.05*(t-45.9);x.save();x.translate(540,1200);x.scale(z,z);x.translate(-540,-1200);scacchiera(t,1560);const b=io(pr(t,47.55,48.05)),r=eo5(pr(t,48.48,48.85)),salto=Math.sin(Math.PI*pr(t,48.48,48.85))*70;
  pezzo('re',720+b*30,1210-b*40,1.02-.12*b,'w',.02*Math.sin(t*2)*(1-b)+b*.16,1-.62*b);pezzo('pedone',350+r*110,1430-r*110-salto,1.42+.22*r,'r');x.restore();
  if(r>0&&r<1){x.strokeStyle=RED;x.lineWidth=6;x.globalAlpha=1-r;x.beginPath();x.ellipse(460,1330,r*260,r*90,0,0,7);x.stroke();x.globalAlpha=1}
  const m=io(pr(t,47.15,47.42));x.save();x.globalAlpha=1-m;P(t,'Quindi la prossima',430,84,[46.0,46.30,46.42]);G(t,'mossa',636,250,46.76,{c:'#fff'});x.restore();
  const n=io(pr(t,48.18,48.36));x.save();x.globalAlpha=1-n;P(t,'non è di',430,88,[47.40,47.54,47.60]);G(t,'Trump',636,250,47.70,{c:'#fff'});x.restore();P(t,'ma è di',430,88,[48.34,48.46,48.52]);G(t,'Cuba',650,290,48.62,{glow:70})}}
