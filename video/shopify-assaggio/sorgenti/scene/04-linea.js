{t:4.7,nome:'Ogni ordine diventa un punto',strati:[
 // + Scheda del grafico
 t=>{if(t<8.0||t>11.4)return;mondo(()=>scheda(-450,-262,900,452,38,sm(t,8.05,8.7)))},
 // + Griglia dei giorni
 t=>{const a=sm(t,5.5,6.1)*(1-.75*sm(t,8.3,9.3));if(a<=0||t>11.4)return;mondo(s=>{x.globalAlpha*=a;x.strokeStyle='rgba(11,122,85,.16)';x.lineWidth=1.6/s;for(let i=0;i<NP;i++){x.beginPath();x.moveTo(PX(i),-108);x.lineTo(PX(i),158);x.stroke()}for(let j=0;j<5;j++){x.beginPath();x.moveTo(-400,158-j*64);x.lineTo(400,158-j*64);x.stroke()}const g=1-sm(t,8.2,8.8);if(g>0){x.globalAlpha*=g;for(let i=0;i<NP;i++)scritta(i+1+' dic',PX(i),171,8.4,'SFS','#5E8574','center',0)}})},
 // + Area sotto la linea
 t=>{const p=TESTA(t);if(t<5.6||t>11.4)return;mondo(()=>{x.beginPath();x.moveTo(-385,158);const n=Math.ceil(p*170);for(let i=0;i<=n;i++){const q=p*i/n;x.lineTo(-385+770*q,PY(valore(q)))}x.lineTo(-385+770*p,158);x.closePath();const g=x.createLinearGradient(0,-105,0,158);g.addColorStop(0,'rgba(120,200,70,.55)');g.addColorStop(1,'rgba(120,200,70,.02)');x.fillStyle=g;x.globalAlpha*=sm(t,5.7,6.2);x.fill()})},
 // + Linea delle vendite
 t=>{const p=TESTA(t);if(t<5.6||t>11.4)return;mondo(s=>{const n=Math.ceil(p*190);x.beginPath();for(let i=0;i<=n;i++){const q=p*i/n,X=-385+770*q,Y=PY(valore(q));i?x.lineTo(X,Y):x.moveTo(X,Y)}x.lineCap=x.lineJoin='round';x.lineWidth=9/Math.pow(s,.72);x.strokeStyle='#0E8F62';x.shadowColor='rgba(60,190,110,.75)';x.shadowBlur=38*Q;x.globalAlpha*=sm(t,5.62,5.9);x.stroke()})},
 // + Punti: erano le notifiche
 t=>{const p=TESTA(t);if(t<5.7||t>11.4)return;mondo(s=>{for(let j=0;j<NP;j++){const u=j/(NP-1),a=pr(t,5.7,5.86),on=p>=u?1:0,k=1+1.3*(on?Math.exp(-(p-u)*60):0),r=(on?6.5:4.5)*k/Math.pow(s,.8);x.globalAlpha=a*(1-.9*sm(t,8.4,9.2));x.fillStyle=on?'#fff':'#9CCB7C';x.strokeStyle='#0E8F62';x.lineWidth=3.4/Math.pow(s,.8);x.beginPath();x.arc(PX(j),PY(on?valore(u):VAL[j]),r,0,7);x.fill();if(on)x.stroke()}})},
 // + Punta luminosa e incasso
 t=>{const a=sm(t,5.8,6.15)*(1-sm(t,8.55,8.95));if(a<=0)return;const p=TESTA(t),[X,Y]=prj(-385+770*p,PY(valore(p)));x.globalAlpha=a;macchia(X,Y,190,'150,230,90',.75);x.fillStyle='#fff';x.strokeStyle='#0E8F62';x.lineWidth=9;x.beginPath();x.arc(X,Y,17+3*Math.sin(t*14),0,7);x.fill();x.stroke();const v='€ '+N$(48210*(.03+.97*Math.pow(TESTA(TF),1.9)));x.font=F('SFH',62);x.letterSpacing='-1.4px';const w=Math.max(250,x.measureText(v).width+72);x.shadowColor='rgba(4,50,34,.4)';x.shadowBlur=50*Q;x.fillStyle=INK;x.beginPath();x.roundRect(X-w/2,Y-172,w,108,54);x.fill();x.shadowBlur=0;x.beginPath();x.moveTo(X-20,Y-66);x.lineTo(X+20,Y-66);x.lineTo(X,Y-42);x.fill();scritta(v,X,Y-96,62,'SFH','#fff','center',-.022)},
 // + Scritta: ogni ordine
 t=>{R(t,'ogni ordine',378,84,5.66,8.2,'#2F5B49')},
 // + Parola chiave: conta
 t=>{R(t,'conta.',560,214,5.88,8.24,VERDE,{f:'SFH',sw:1,ls:.045,glow:'rgba(120,200,70,.55)',gb:60})},
]}
