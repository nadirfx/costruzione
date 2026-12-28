{t:1.5,nome:'Dentro l’orologio',tipo:'taglio',vig:.45,sfoca:20,striscia:1,
 // the camera dives into his watch: the dial becomes the next scene
 mov(t){const u=ei(pr(t,2.86,3.42)),z=Math.exp(lerp(Math.log(spinta(t)),Math.log(8.5),u)),wx=402,wy=1708,cx=600,cy=600,s0=cx+(wx-cx)*spinta(t),s1=cy+(wy-cy)*spinta(t),k=1-Math.pow(1-u,2.2);return{z,cx,cy,dx:lerp(s0,540,k)-(cx+(wx-cx)*z),dy:lerp(s1,640,k)-(cy+(wy-cy)*z)}},
 d(t){stanza(t);const w=pr(t,2.6,3.0);if(w>0)anello(402,1708,lerp(150,74,eo(w)),1,0,-1.57,-1.57+R2*eo(w),3,1)},
 sopra(t){const v={via:3.12};KW(t,'self',1215,158,.44,{via:1.5});KW(t,'realization',1360,158,.66,{via:1.5});
  T(t,"So I'm constantly",1110,84,[1.56,1.82,2.0],{...v,gr:2.5});KW(t,'aware',1250,168,2.54,v)}}
