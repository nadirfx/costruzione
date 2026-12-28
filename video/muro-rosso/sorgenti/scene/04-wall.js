{t:6.77,nome:'Wall: piccolo davanti al muro',tipo:'taglio',vig:.7,
 // ends exactly on the camera of the next shot, so the wall does not jump
 mov(t){const u=eo(pr(t,6.77,8.35));return{z:lerp(1.62,zoom(8.45),u),cx:540,cy:330,dx:scossa(t,74),dy:scossa(t,91)}},
 d(t){const f=1-pr(t,8.15,8.44),e=Math.exp(-(t-6.77)*5);
  x.fillStyle='#050204';x.fillRect(-200,-200,1500,2400);
  muro(b=>({a:1}),540+260*Math.sin((t-6.77)*1.7),760,.40+.5*e,560);
  x.save();x.globalAlpha=f;
  const k=x.createRadialGradient(540,690,60,540,690,520);k.addColorStop(0,'rgba(6,1,3,.80)');k.addColorStop(1,'rgba(6,1,3,0)');x.fillStyle=k;x.fillRect(-100,100,1300,1200);
  luce(540,690,800,.5*e);
  const g=x.createLinearGradient(0,1180,0,1300);g.addColorStop(0,'rgba(5,2,4,0)');g.addColorStop(1,'#050204');x.fillStyle=g;x.fillRect(-200,1180,1500,900);
  luce(540,1205,260,.5,'255,220,214');
  x.shadowColor='#fff';x.shadowBlur=34*Q;persona(540,1170,1.7*eo5(pr(t,7.1,7.5)),'#fff');x.restore();
  polvere(t*1.5,60,1,.8);
  onda(t,6.77,540,700,1300,.7,30);lampo(t,6.77,.35)
 },
 sopra(t){
  KW(t,'wall',820,340,6.77,{glow:1.3});
  T(t,'And that wall means that',980,80,[7.15,7.27,7.53,8.15,8.35])
 }}