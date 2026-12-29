{t:8.45,nome:'Pay to play: piovono monete',tipo:'taglio',vig:.45,
 mov:camera,
 d(t){
  stanza(t,{fx:io(pr(t,8.9,9.2))*(1-pr(t,9.8,10)),dietro(){monete(t,8.95,false)},davanti(){monete(t,9.05,true)}});
  muro(cade(t,8.45),540+260*Math.sin((t-6.77)*1.7),760,.40,560)
 },
 sopra(t){segue(t,()=>{
  T(t,'you either have to',1110,82,[8.45,8.59,8.77,8.91]);
  KW(t,'pay to play',1290,170,9.05,{max:640})
 })}}