{t:25.90,nome:'Blackout',colpi:[26.03],dir:[1,0],d(t){ // blackout: the city goes dark
  const u=t-25.9;const off=t<26.05?1:(t<26.12?.15:t<26.18?.8:t<26.26?.1:t<26.31?.5:0);cover(IM.havana,1.16+u*.05,-30+u*20,0,0,1);x.fillStyle=`rgba(2,2,4,${.93-.75*off})`;x.fillRect(0,0,W,H);if(off>.5){shade(.4,.8,0)}
  K(t,'BLACKOUT',980,260,26.03,{c:off>.3?'#fff':'#9a9aa5',glow:off>.3?60:6,st:0,du:.05});L(t,'I',712,60,[25.95])}}
