{t:0,nome:'E se ti perdessi adesso?',strati:[
 // + Luce dietro la domanda, finché la città c'è
 t=>ARIA(t,-3,-.46,600),
 // + Il puntino blu, solo nel buio
 t=>PUNTO(t),
 // + La domanda è già lì al primo fotogramma
 t=>R(t,'e se ti perdessi',420,104,-2.2,.44,TINTA(t,'#17202E','#FFFFFF'),{alone:`rgba(255,255,255,${.9*(1-BUIO(t))})`,ab:46}),
 // + Parola chiave: adesso, e la città crolla
 t=>R(t,'adesso?',600,218,-.56,.44,TINTA(t,'#1A73E8','#FFFFFF'),{f:'SFH',ls:.045,sw:1,glow:'rgba(120,175,255,.75)',gb:64}),
 // + Scritta nel buio: tranquillo
 t=>R(t,'tranquillo.',520,150,.66,1.62,'#fff',{f:'SFH',ls:.04,glow:'rgba(150,190,255,.45)',gb:46}),
]}
