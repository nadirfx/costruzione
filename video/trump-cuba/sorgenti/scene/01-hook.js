{t:0,nome:'Hook',colpi:[1.44],dir:[0,0],d(t){ // hook
  const o0=1-eo(pr(t,-.15,1.35));
  x.fillStyle=RED;x.fillRect(0,0,W,H);const g=x.createRadialGradient(540,780,100,540,820,1150);g.addColorStop(0,'rgba(255,60,70,.55)');g.addColorStop(1,'rgba(70,0,8,.85)');x.fillStyle=g;x.fillRect(0,0,W,H);x.save();x.translate(540,820);x.scale(1.02+.5*o0+.05*t,1.02+.5*o0+.05*t);x.rotate(t*.02);x.translate(-540,-820);dots(t);x.restore();for(let k=0;k<3;k++){const q=(t*.75+k/3)%1;x.strokeStyle=`rgba(255,235,235,${.30*(1-q)})`;x.lineWidth=5;x.beginPath();x.arc(540,640,q*1100,0,7);x.stroke()}
  const z=1.0+.42*o0+.06*pr(t,.3,1.9)+.08*eo5(pr(t,1.42,1.75));
  const im=IM.head,h=1500*z,w=h*im.width/im.height;
  // portrait: black falls into shadow, the face keeps its light
  x.save();x.translate(540+Math.sin(t*1.3)*6+Math.sin(t*70)*9*Math.exp(-t*7),640-70*o0);x.shadowColor='rgba(0,0,0,.8)';x.shadowBlur=70*Q;x.drawImage(IM.head,-w*HX,-h*HY,w,h);x.restore();
  shade(.15,1,0);const q=x.createLinearGradient(0,960,0,1240);q.addColorStop(0,'rgba(0,0,0,0)');q.addColorStop(1,'rgba(0,0,0,.95)');x.fillStyle=q;x.fillRect(0,960,W,960);
  K(t,'TRUMP HA APPENA',1118,96,-.3,{st:0,du:.01,glow:14,pop:0});K(t,'ATTACCATO',1262,150,1.02,{});K(t,'CUBA',1555,320,1.44,{c:RED,st:.03,glow:60,max:760});flash(t,1.46,'255,40,50',.75)}}
