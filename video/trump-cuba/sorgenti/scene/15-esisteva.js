{t:29.36,nome:'Esisteva davvero?',colpi:[30.79,31.25],tipo:'taglio',d(t){ // the depots become a dashed outline and dissolve
  const g=io(pr(t,30.45,31.4));pelle(t,1-.4*g,540,1000,.15+.8*pr(t,31.2,31.5));x.save();x.translate(540,1080);x.scale(.94+.03*(t-29.3),.94+.03*(t-29.3));x.translate(-540,-1080);factory(t,1070,.92,{grow:pr(t,29.2,29.8),gone:g,dash:g>.02?[14,12]:null,fill:g>.02?'rgba(20,20,24,.15)':'rgba(20,20,24,.92)',c:g>.3?'rgba(227,18,43,.95)':WH});x.restore();
  for(let i=0;i<60;i++){if(rnd(i)>g)continue;const u=(t-30.5)*(.5+rnd(i+3));x.fillStyle=i%3?'rgba(255,255,255,.7)':RED;x.fillRect(200+rnd(i+1)*680+u*40,1300-rnd(i+2)*420-u*190,5,5)}
  const m=io(pr(t,30.55,30.82));x.save();x.globalAlpha=1-m;P(t,'Quella fabbrica di',500,84,[29.41,29.65,30.03]);G(t,'droni',680,220,30.11,{c:'#fff'});x.restore();
  G(t,'esisteva',520,214,30.77,{c:'#fff',st:.02});G(t,'davvero?',720,226,31.23,{st:.02,glow:70})}}
