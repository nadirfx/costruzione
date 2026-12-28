{t:0,nome:'Sinistra normale, destra Opus 5.6',fine:15.9,tipo:'taglio',fermo:1,vig:0,d(t){
  const p=colpo(t);fondo(t);
  // left: the clip as it was. right: the same moment, edited
  carta(LX,1,()=>{x.save();x.clip();if(VF)x.drawImage(VF,0,0,VF.width/2,VF.height,0,0,CW,CH);x.restore();x.lineWidth=2.5;x.strokeStyle='rgba(190,196,206,.30)';x.stroke()});
  carta(RX,1+.014*p,()=>{x.save();x.shadowColor=`rgba(${BL},${.5+.5*Math.min(1,p)})`;x.shadowBlur=(70+100*p)*Q;x.fillStyle='#050608';x.fill();x.restore();
    x.save();x.clip();if(VF)x.drawImage(VF,VF.width/2,0,VF.width/2,VF.height,0,0,CW,CH);x.restore();x.lineWidth=4;x.strokeStyle=`rgba(${lerp(90,225,Math.min(1,p))},200,255,.95)`;x.stroke()});
  KW(t,'senza editing',343,62,-.6,{x:LX+CW/2+8,c:'#AEB4C0',glow:.15,nolight:1,max:400});
  const X=RX+CW/2+34,s=66;KW(t,'Opus 5.6',343,s,-.6,{x:X,max:400});
  // the light sweep comes back on every strong beat
  x.font=F('SFBI',s);x.letterSpacing=-s*.03+'px';const w=x.measureText('Opus 5.6').width;claude(X-w/2-32,320,68*(1+.12*Math.min(1,p)),1,t*.35+p*.25);
  timeline(t)
}}