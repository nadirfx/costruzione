{t:15.6,nome:'Il primo ordine parte stanotte',fine:18.7,strati:[
 // + L'Italia si apre in luce
 t=>{t-=DT;RD=DT;if(t<11.3)apri(t,10.5,11.25,540,1010,firma,'#D8F26A');else firma(t)},
 // + Notifiche che ti volano incontro
 t=>{t-=DT;RD=DT;if(t<10.9)return;const L=[];for(let i=0;i<26;i++){const D=1900-((t*430+rnd(i*3)*2500)%2500),a=rnd(i*5.3)*R2,r=930+420*rnd(i*2.7);L.push([D,i,Math.cos(a)*r,Math.sin(a)*r*1.5])}L.sort((a,b)=>b[0]-a[0]);for(const[D,i,X,Y]of L)vola(i,X,Y,D,(rnd(i)-.5)*.3,1,sm(t,10.95,11.6)*cl((950-D)/350)*cl((D+560)/300)*.75)},
 // + Logo ufficiale
 t=>{t-=DT;RD=DT;const e=molla(t,10.66,.8,8);if(e<=0)return;const y=mix(690,500,sm(t,10.85,11.35))+Math.sin(t*1.5)*6;macchia(540,y,520,'149,220,90',.42*cl((t-10.7)*3));x.translate(540,y);x.rotate((1-e)*-.5);x.scale(e,e);x.shadowColor='rgba(180,240,110,.7)';x.shadowBlur=80*Q;borsa(0,0,mix(400,285,sm(t,10.85,11.35)),'#fff')},
 // + Nome ufficiale: Shopify
 t=>{t-=DT;RD=DT;nome(t,540,772,600,11.2)},
 // + Scritta: il tuo primo ordine
 t=>{t-=DT;RD=DT;R(t,'il tuo primo ordine',1010,78,11.5,99,'#CFE8D8')},
 // + Parola chiave: parte stanotte
 t=>{t-=DT;RD=DT;R(t,'parte stanotte.',1155,150,11.72,99,'#D2F36B',{f:'SFH',sw:1,max:740,ls:.04,glow:'rgba(180,240,110,.6)',gb:60})},
 // + Firma e avviso
 t=>{t-=DT;RD=DT;R(t,'@nadirdesign.ai',1315,46,12.2,99,'#A9D24F');R(t,'concept non ufficiale · dati di esempio',1385,34,12.3,99,'#8FB5A2',{st:.03})},
]}
