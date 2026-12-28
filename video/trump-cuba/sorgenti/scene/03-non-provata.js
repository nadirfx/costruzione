{t:2.08,nome:'Non è ancora stata provata',colpi:[3.52],tipo:'zoom',d(t){ // doubt
  const q=eo(pr(t,3.5,3.9));pelle(t,1.1,540,880,.25+q*.9);[[170,520,430,-.2],[905,700,330,.25],[215,1330,360,.18],[880,1420,460,-.16]].forEach(([X,Y,s,r],i)=>contorno('?',X+Math.sin(t*1.1+i)*14,Y-(t-2)*26,s,r+Math.sin(t*.9+i*2)*.08,.55*pr(t,2.15+i*.12,2.5+i*.12)));
  const k=io(pr(t,2.86,3.2));x.save();x.globalAlpha=1-k*.0;P(t,'Ma c\'è una cosa',lerp(900,760,k),lerp(96,66,k),[2.10,2.22,2.36,2.50],{a:1-.45*k});x.restore();
  P(t,'che non è ancora stata',880,72,[2.74,2.84,2.94,2.98,3.26]);G(t,'provata',1072,226,3.50,{st:.022,glow:80})}}
