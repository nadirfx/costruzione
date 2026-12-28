{t:1.42,nome:'Hook · Cuba',colpi:[1.46],tipo:'taglio',d(t){ // the island is hit
  const [a,b]=scossa(t,1.44,30);x.translate(a,b);pelle(t,1,540,860,1.2);const u=eo5(pr(t,1.40,1.9));
  for(let k=0;k<3;k++){const r=t-1.44-k*.07;if(r>0){x.strokeStyle=`rgba(255,90,100,${.75*cl(1-r*1.6)})`;x.lineWidth=9-k*2;x.beginPath();x.ellipse(540,800,r*1500,r*820,0,0,7);x.stroke()}}
  isola(t,540,800,lerp(1240,900,u)+30*(t-1.4),{h:34,rot:-.05+.03*u,glow:90});schizzo(t,1.44,540,800,'#fff',34,640);
  P(t,'ha appena attaccato',560,84,[1.0]);G(t,'Cuba',1200,330,1.43,{c:'#fff',st:.02,glow:34});flash(t,1.42,'255,255,255',.9)}}
