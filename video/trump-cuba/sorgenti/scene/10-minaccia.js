{t:21.60,nome:'Minaccia nazionale',colpi:[22.87,23.29],tipo:'zoom',d(t){ // red light closes on the island
  const h=eo(pr(t,22.85,23.2));pelle(t,.8,540,960,.2+1.0*h+.12*Math.sin(t*7)*h);
  x.save();x.globalAlpha=.9;isola(t,540,1230,640+22*(t-21.6),{h:18,rot:-.03,c:h>.5?RED:'#D8D5CF',lato:h>.5?'#6d0714':'#77736b',glow:20+70*h});x.restore();
  if(h>0){for(let k=0;k<3;k++){const q=((t-22.87)*.7+k/3)%1;x.strokeStyle=`rgba(227,18,43,${.75*(1-q)*h})`;x.lineWidth=5;x.beginPath();x.ellipse(540,1230,90+q*560,50+q*320,0,0,7);x.stroke()}}
  P(t,'Trump la dichiara una',560,78,[21.67,22.17,22.29,22.71]);G(t,'minaccia',742,216,22.85,{st:.018});G(t,'nazionale',900,190,23.26,{c:'#fff',st:.018})}}
