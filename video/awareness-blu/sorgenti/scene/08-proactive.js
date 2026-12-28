{t:12.8,nome:'Proactive awareness: esplode',tipo:'taglio',fermo:1,vig:.45,
 d(t){const B=14.06,h=t>B?1:0,c=ei(pr(t,12.9,B)),e=h?Math.exp(-(t-B)*2.2):0,dy=giu(t),sh=h?18*Math.exp(-(t-B)*9):0,z=(1.13+.03*c)*(1-(h?.05*eo(pr(t,B,B+.5)):0))+(h?.025*pr(t,B+.5,15.9):0);
  x.save();x.translate(Math.sin(t*95)*sh,Math.cos(t*83)*sh);
  stanza(t,{fx:h?1:io(pr(t,13.36,13.62)),z,dy,buio:h?.5-.25*e:.66,luce:h?.62+.38*e:.12+.05*c,alone:h?.95:.12+.2*c,ombra:.45,dietro(){
    if(!h){const n=eo(pr(t,13.4,13.8));for(let i=0;i<70;i++){const q=(rnd(i)+t*(.5+c*1.6))%1,a=rnd(i+3)*R2,r=lerp(980,40,q);x.save();x.globalCompositeOperation='screen';x.globalAlpha=n*cl(q*3)*cl((1-q)*4)*.9;x.strokeStyle=BLU;x.lineWidth=2.5;x.beginPath();x.moveTo(600+Math.cos(a)*r,560+dy*.6+Math.sin(a)*r);x.lineTo(600+Math.cos(a)*(r+40+90*c),560+dy*.6+Math.sin(a)*(r+40+90*c));x.stroke();x.restore()}}
    else{raggi(t,B,590,760);const r=(t-B)*.5;anello(590,780,540+30*eo(pr(t,B,B+.6)),1,0,-1.9+r,-1.9+r+R2*.8*eo5(pr(t,B,B+.6)),8,.9);anello(590,780,640,1,0,1-r,1-r+R2*.4*eo5(pr(t,B,B+.7)),3,.6);onda(t,B,590,760,1500,1,40);onda(t,B+.12,590,760,1200,1,16);onda(t,14.66,590,760,900,.8,12);
      KW(t,'proactive',433,182,B,{max:735,x:532,q:1.1})}}});
  if(h){T(t,'awareness',536,98,[14.66],{});}x.restore();
  T(t,"It's not an",1110,84,[11.26,11.44,11.62],{gr:12.3,via:12.76});KW(t,'awareness',1410,160,12.22,{via:13.1});x.save();x.translate(0,Math.min(200,dy));T(t,"It's a",1130,104,[12.88,13.34],{via:13.66,dv:.14});x.restore();lampo(t,B,.36)}}
