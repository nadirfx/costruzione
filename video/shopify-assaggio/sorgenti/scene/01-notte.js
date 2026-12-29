{t:0,nome:'Le 2 di notte: zero ordini',strati:[
 // + Sfondo: notte
 t=>{if(t<6)notte(t);else if(t<11.3)giorno(t)},
 // + Notifiche lontane, dietro il numero
 t=>PIOGGIA(t,true),
 // + Il mondo si apre: dal buio alla luce
 t=>{if(t<6)apri(t,5.22,5.98,540,860,giorno,'#D8F26A')},
 // + Contatore gigante
 t=>{if(t>5.95)return;const u=sm(t,5.15,5.85),b=1+.05*Math.exp(-Math.max(0,t-2)*5)*(t>2?1:0);mondo(()=>{x.globalAlpha*=1-pr(t,5.6,5.9);x.scale(b,b);const L=pr(t,5.3,5.6);contatore(t,mix(0,232,u),mix(170,-338,u),mix(560,84,u),mix(1010,260,u),rgb([255,255,255],[10,42,32],L),L<1?`rgba(149,191,71,${.55*(1-L)})`:null)})},
 // + Scritta: ordini nel tuo negozio
 t=>{R(t,'ordini nel tuo negozio',1222,66,-.6,4.95,'#B9D8C6')},
 // + Scritta: sono le 2 di notte
 t=>{R(t,'sono le 2 di notte',332,76,-.6,2.72,'#fff',{glow:'rgba(255,255,255,.5)'})},
]}
