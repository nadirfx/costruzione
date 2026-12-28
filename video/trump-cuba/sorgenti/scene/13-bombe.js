{t:26.86,nome:'Le bombe',colpi:[27.53],dir:[0,-1],d(t){ // impact
  const go=t>27.53,[a,b]=scossa(t,27.53,34);x.translate(a,b);pelle(t,1,540,900,.4+(go?1.6*Math.exp(-(t-27.53)*2.2):0)+.5*go);
  for(let i=0;i<9;i++){const a=26.95+i*.05,k=pr(t,a,27.56+i*.015);if(k>0&&k<1){const X=540+(i-4)*112,Y=lerp(-140,1500,k*k);x.fillStyle='rgba(255,255,255,.12)';x.fillRect(X-4,Y-460,8,430);bomb(X,Y,1.6,i%3===1?RED:'#fff',1)}}
  if(go){const r=t-27.53;for(let k=0;k<3;k++){x.strokeStyle=`rgba(255,80,90,${cl(1-r*1.5)*.8})`;x.lineWidth=12-k*3;x.beginPath();x.arc(540,900,r*(1700-k*400)+20,0,7);x.stroke()}schizzo(t,27.53,540,900,RED,40,760);schizzo(t,27.55,540,900,'#fff',22,560)}
  P(t,'E adesso',720,96,[26.89,27.01]);G(t,'le bombe',960,260,27.44,{st:.012,glow:70});flash(t,27.53,'255,255,255',.95)}}
