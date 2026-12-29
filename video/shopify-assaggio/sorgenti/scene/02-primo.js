{t:1.1,nome:'Arriva il primo ordine',strati:[
 // + Onda di luce
 t=>{const u=pr(t,2,2.9);if(u<=0||u>=1)return;x.globalCompositeOperation='screen';x.globalAlpha=(1-u)*.9;x.strokeStyle='#C9F06A';x.shadowColor=LIME;x.shadowBlur=80*Q;x.lineWidth=40*(1-u)+2;x.beginPath();x.arc(540,860,120+900*eo(u),0,7);x.stroke()},
 // + Prima notifica
 t=>{if(t<1.72||t>5.9)return;const c=S5(pr(t,5.18,5.8)),y=mix(-1100,-392,molla(t,1.72,.62,8));vola(0,mix(0,PX(0),c),mix(y,PY(VAL[0]),c),mix(-30,0,c),-.02*(1-c),mix(1.06,.02,c),1-pr(t,5.65,5.85))},
 // + Scritta: poi arriva il primo
 t=>{R(t,'poi arriva il primo.',1330,82,2.12,3.32,'#fff',{glow:'rgba(255,255,255,.5)'})},
]}
