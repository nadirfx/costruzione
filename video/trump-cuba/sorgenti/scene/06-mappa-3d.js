{t:14.72,nome:'Mappa 3D',colpi:[16.39, 17.53, 18.53, 19.89],dir:[0,-1],d(t){ // the map
  const a=io(pr(t,14.7,16.9)),b=io(pr(t,17.3,19.2)),c=io(pr(t,19.4,20.9));const f=ME(-81.4,27.6),h=ME(-81.5,23.75);
  map(t,{cx:lerp(f[0],h[0],a)+b*30,cy:lerp(f[1]-250,h[1]+20,a),zoom:lerp(.75,1.75,a)+b*.75-c*.18,tilt:lerp(.18,.92,a)-b*.10,rot:lerp(-.30,.10,a)-b*.16-c*.08},{cuba:eo(pr(t,17.53,17.9)),us:.55*eo(pr(t,19.85,20.2)),cubaH:lerp(8,26,eo5(pr(t,17.53,18)))});
  L(t,'Per capire come ci siamo arrivati',340,54,[14.79,14.93,15.29,15.45,15.59,15.77]);K(t,'GUARDA LA MAPPA',480,140,16.39,{});
  const A=P3(...ME(-81.68,24.53),6),B=P3(...ME(-81.45,23.14),14),k=eo(pr(t,18.45,19.25));if(k>0){x.save();x.strokeStyle='#fff';x.shadowColor=RED;x.shadowBlur=30*Q;x.lineWidth=7;x.setLineDash([20,13]);x.lineDashOffset=-t*40;x.beginPath();x.moveTo(B[0],B[1]);x.lineTo(lerp(B[0],A[0],k),lerp(B[1],A[1],k));x.stroke();x.restore()}
  pin(-81.68,24.53,t,19.69,'#fff','FLORIDA',0,-70);pin(-81.45,23.14,t,17.53,RED,'CUBA',0,250);
  if(t>18.4){const n=Math.floor(140*eo(pr(t,18.53,19.15))+1e-6);K(t,`${n} KM`,1500,230,18.53,{st:0,glow:44});L(t,'circa',1262,56,[18.17]);tag(t,'IN LINEA D\'ARIA',1600,19.3,{s:20,bg:'rgba(255,255,255,.1)',c:'rgba(255,255,255,.7)'})}}}
