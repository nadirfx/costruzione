{t:9.7,nome:'Gli ordini partono sulla mappa',strati:[
 // + La mappa si apre dal pulsante
 t=>{if(t>10.45&&t<17.2){const[bx,by]=prj(18,552);if(t<11.3)apri(t,10.5,11.25,bx,by,mare,'#D8F26A');else mare(t)}},
 // + Percorsi luminosi
 t=>{if(t<10.95||t>17.2)return;MK=camMappa(t);x.lineCap='round';for(const[a,b,at,d]of VIAGGI){const u=S5(pr(t,at,at+d));if(u<=0)continue;const A=LUOGO[a],B=LUOGO[b],h=Math.hypot(A[0]-B[0],A[1]-B[1])*.34;x.beginPath();for(let i=0;i<=40;i++){const p=arco(A,B,h,u*i/40);i?x.lineTo(p[0],p[1]):x.moveTo(p[0],p[1])}const w=Math.max(5,3.1*Math.min(3.2,MK.z));x.strokeStyle='rgba(6,50,36,.35)';x.lineWidth=w+7;x.stroke();x.strokeStyle='#fff';x.shadowColor='#F0FFB0';x.shadowBlur=30*Q;x.lineWidth=w;x.stroke();x.shadowBlur=0}},
 // + Arrivi nelle città
 t=>{if(t<10.9||t>17.2)return;MK=camMappa(t);const V=[['Milano','Milano',10.6,.3],...VIAGGI];V.forEach(([a,b,at,d],i)=>{const T=at+d*.93,e=molla(t,T,.6,8),c=LUOGO[b],p=M3(c[0],c[1],2);if(e<=0)return;const u=pr(t,T,T+.8);x.save();x.translate(p[0],p[1]);x.scale(1,Math.cos(MK.p)+.12);if(u<1){x.globalAlpha=1-u;x.strokeStyle='#fff';x.lineWidth=9*(1-u)+1;x.beginPath();x.arc(0,0,20+110*eo(u),0,7);x.stroke();x.globalAlpha=1}x.fillStyle='#0B5B40';x.beginPath();x.arc(0,0,15*e,0,7);x.fill();x.fillStyle='#fff';x.beginPath();x.arc(0,0,8*e,0,7);x.fill();x.restore()})},
 // + Pacchi in viaggio
 t=>{if(t<10.9||t>17.2)return;MK=camMappa(t);const conv=S5(pr(t,16.05,16.75));VIAGGI.forEach(([a,b,at,d],i)=>{if(t<at)return;const u=S5(pr(t,at,at+d)),A=LUOGO[a],B=LUOGO[b],h=Math.hypot(A[0]-B[0],A[1]-B[1])*.34,p=arco(A,B,h,u),e=molla(t,at,.5,7),su=mix(0,46,sm(t,at+d*.8,at+d+.25)),s=mix(66,92,cl((MK.z-.86)/1.6));ico(mix(p[0],540,conv),mix(p[1]-su,1010,conv)+Math.sin(t*3+i)*3,s*e*(1-.45*conv),1)})},
 // + Etichetta di Roma e Napoli
 t=>{MK=camMappa(t);const a=pr(t,12.2,12.4)*(1-pr(t,13.0,13.3));if(a<=0)return;const p=M3(...LUOGO.Roma,2),e=molla(t,12.2,.6,8);x.globalAlpha*=a;x.translate(p[0],p[1]+88);x.scale(e,e);x.shadowColor='rgba(0,30,20,.45)';x.shadowBlur=40*Q;x.fillStyle=INK;x.beginPath();x.roundRect(-205,-42,410,84,42);x.fill();x.shadowBlur=0;scritta('Consegnato · Roma',0,14,41,'SFH','#fff','center')},
 // + Scritta: da casa tua
 t=>{R(t,'da casa tua',372,84,11.5,16.0,'#D5EFD9',{glow:'rgba(4,32,26,.9)',gb:30})},
 // + Parola chiave: ovunque
 t=>{R(t,'ovunque.',530,178,12.55,16.0,'#D2F36B',{f:'SFH',sw:1,ls:.045,glow:'rgba(190,245,110,.75)',gb:60})},
]}
