{t:26.86,nome:'Le bombe',colpi:[27.53],dir:[0,-1],d(t){ // bombs
  const s=pr(t,27.5,27.6),sh=t>27.53?Math.exp(-(t-27.53)*7)*26:0;x.save();x.translate(Math.sin(t*90)*sh,Math.cos(t*77)*sh);glowBG(t,1+2.2*Math.exp(-Math.max(0,t-27.53)*3)*(t>27.53?1:0),540,900);
  for(let i=0;i<9;i++){const a=26.95+i*.055,k=pr(t,a,27.6+i*.02);if(k>0&&k<1){const X=540+(i-4)*112,Y=lerp(-140,1500,k*k);x.fillStyle='rgba(255,255,255,.10)';x.fillRect(X-5,Y-420,10,400);bomb(X,Y,1.5,'#fff',.9)}}
  if(t>27.53){const r=(t-27.53);for(let k=0;k<3;k++){x.strokeStyle=`rgba(255,80,90,${cl(1-r*1.5)*.7})`;x.lineWidth=10-k*3;x.beginPath();x.arc(540,960,r*(1500-k*380)+20,0,7);x.stroke()}}
  L(t,'E adesso',640,76,[26.89,27.01]);K(t,'LE BOMBE',1040,300,27.50,{c:RED,st:.012,glow:80,max:960});x.restore();flash(t,27.53,'255,255,255',.95)}}
