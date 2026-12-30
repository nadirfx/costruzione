{t:10.6,nome:'Sbagli strada, ne trova un altra',strati:[
 // + Luce dietro le scritte
 t=>ARIA(t,9.6,11.2,470),
 // + Scritta: sbagli strada?
 t=>R(t,'sbagli strada?',430,118,9.72,11.32,INK,{f:'SFH',ls:.035,alone:'rgba(255,255,255,.95)',ab:46}),
 // + Parola chiave: ne trova un'altra
 t=>R(t,"ne trova un'altra.",570,124,10.28,11.32,BLU,{f:'SFH',ls:.04,sw:1,alone:'rgba(255,255,255,.95)',ab:50,glow:'rgba(66,133,244,.55)',gb:56}),
 // + Nuove indicazioni
 t=>CARTELLO(t,11.45,12.4,TAPPE.due,ST.s-S2,1),
]}
