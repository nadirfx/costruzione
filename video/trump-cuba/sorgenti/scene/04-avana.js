{t:4.42,nome:'Avana, le due di notte',colpi:[4.8,6.06],dir:[1,0],d(t){ // full photo, clock, port
  const u=t-4.42;cover(IM.havana,1.24+u*.045,40-u*46,-20-u*10,-.012+u*.004);x.fillStyle='rgba(60,0,8,.20)';x.fillRect(0,0,W,H);shade(.45,.95,.12);
  for(let i=0;i<26;i++){const a=.35+.65*Math.abs(Math.sin(t*(2+rnd(i)*5)+i));x.fillStyle=`rgba(255,214,150,${.5*a})`;x.shadowColor='#FFC670';x.shadowBlur=16*Q;x.beginPath();x.arc(120+rnd(i+4)*640-u*30,742+rnd(i+8)*36,2.2,0,7);x.fill()}x.shadowBlur=0;
  const k=io(pr(t,5.5,5.95));x.save();x.globalAlpha=1-k;x.translate(0,-k*180);P(t,'Sono le',560,84,[4.46,4.70]);G(t,Math.sin(t*10)>-.2||t<5.02?'02:00':'02 00',800,300,4.78,{c:'#fff',st:.03});P(t,'di notte',925,84,[4.92,5.02]);x.restore();
  P(t,'Porto',830,92,[5.76]);G(t,'dell\'Avana',1014,206,6.02,{st:.014,glow:60})}}
