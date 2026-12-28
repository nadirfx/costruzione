{t:34.10,nome:'Lo dicono solo loro',colpi:[35.39,35.59],tipo:'taglio',d(t){ // a whole crowd, only one lights up
  const g=io(pr(t,35.36,35.75));pelle(t,.9,540,1180,.1+.9*g);const z=1+.10*io(pr(t,34.1,36));x.save();x.translate(540,1200);x.scale(z,z);x.translate(-540,-1200);
  for(let r=0;r<6;r++)for(let c=0;c<8;c++){const i=r*8+c,X=540+(c-3.5)*104,Y=930+r*112,u=eo(pr(t,34.02+rnd(i)*.45,34.3+rnd(i)*.45)),io2=r===2&&c===4;persona(X,Y+(1-u)*50+Math.sin(t*3+i)*2,1.12*u,io2&&g>.02?RED:'#E9E6DF',io2?Math.max(.62*u,g):u*lerp(.62,.10,g));if(io2&&g>0){x.save();x.globalAlpha=g;x.shadowColor=RED;x.shadowBlur=70*Q;persona(X,Y,1.12+.5*g,RED);x.restore()}}x.restore();
  P(t,'Ma per ora lo dicono',480,84,[34.13,34.29,34.47,34.95,35.07]);G(t,'solo loro',676,232,35.37,{st:.018,glow:60})}}
