{t:4.42,nome:'Avana 02:00',colpi:[4.8, 6.0],dir:[1,0],d(t){ // Havana, 2 am
  const u=t-4.42;cover(IM.havana,1.10+u*.05,30-u*34,0);x.fillStyle='rgba(20,0,4,.12)';x.fillRect(0,0,W,H);shade(.55,.92,.05);
  L(t,'Sono le',350,64,[4.46,4.70]);const blink=Math.sin(t*9)>0||t<4.95;K(t,'02',650,300,4.80,{x:330,max:420,glow:40});if(blink)K(t,':',620,300,4.84,{x:540,glow:40,pop:0});K(t,'00',650,300,4.92,{x:750,max:420,glow:40});L(t,'di notte',775,64,[4.92,5.02]);
  L(t,'Porto',1252,66,[5.76]);K(t,'DELL\'AVANA',1460,190,6.00,{c:RED,glow:44});tag(t,'FOTO: LUNGOMARE DELL\'AVANA',1600,5.3,{s:20,bg:'rgba(0,0,0,.55)',c:'rgba(255,255,255,.75)'})}}
