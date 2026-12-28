{t:6.70,nome:'Caccia F-35',colpi:[7.22],tipo:'taglio',vig:.12,d(t){ // the jet crosses a cream page and leaves its shadow
  crema(t,{arco:1});const e=eo5(pr(t,6.66,7.3)),v=ei(pr(t,7.95,8.36)),X=lerp(-760,548,e)+v*1500+(t-7)*24,Y=lerp(1420,1130,e)-v*620-(t-7)*12+Math.sin(t*3)*6,r=-.10+.03*Math.sin(t*2)-v*.25;
  x.save();x.globalAlpha=.20;x.filter=`blur(${16*Q}px) brightness(0)`;img(IM.jet,X-50,Y+250,900,r*.6);x.restore();
  for(let i=0;i<16;i++){const yy=700+rnd(i)*800,s=((rnd(i+5)*1400-t*1900*(.5+rnd(i+2)))%1500+1500)%1500-220;x.fillStyle=`rgba(20,20,20,${.07+.10*rnd(i+1)})`;x.fillRect(s,yy,120+rnd(i+7)*230,3)}
  ombra(34,34,.35);img(IM.jet,X,Y+110,1130,r);via();
  P(t,'caccia',470,96,[6.80],{c:INK});G(t,'F-35',742,330,7.18,{su:1,st:.03})}}
