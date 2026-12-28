{t:8.36,nome:'32 bombe di precisione',colpi:[8.44,8.98],tipo:'taglio',d(t){ // 32 bombs, one by one, then they drop
  const n=Math.floor(32*eo(pr(t,8.38,8.96))+1e-6);pelle(t,1,540,760,.5);const go=pr(t,9.9,10.95);
  for(let i=0;i<32;i++){const c=i%8,r=i>>3,on=i<n,a=8.38+i*.018,u=eo(pr(t,a,a+.22)),f=ei(cl(go*1.7-rnd(i)*.6));if(!on)continue;const X=540+(c-3.5)*97,Y=1040+r*122+(1-u)*-120+f*1300;bomb(X,Y,.92*(1.5-.5*u),i%5===0?RED:'#F6F4F1',u);if(f>0){x.fillStyle='rgba(255,255,255,.10)';x.fillRect(X-3,Y-260,6,210)}}
  G(t,String(Math.max(1,n)),640,390,8.36,{c:'#fff',st:0,pop:.4,glow:30});P(t,'bombe di precisione',770,86,[8.99,9.28,9.40]);const k=eo(pr(t,10.0,10.25));if(k>0)P(t,'dice Trump',884,64,[10.02,10.28],{c:'#FF5A6A'})}}
