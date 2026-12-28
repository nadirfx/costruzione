{t:10,nome:'Learn: le lezioni si sbloccano',tipo:'taglio',vig:.45,
 mov:camera,
 d(t){
  stanza(t,{fx:io(pr(t,10.35,10.75)),luce:.35+.3*pr(t,11.17,11.3),dietro(){lezioni(t,10.4,11.17)}})
 },
 sopra(t){segue(t,()=>{
  T(t,'you have to pay',1110,80,[10.03,10.11,10.23,10.35],{gr:10.8});
  T(t,'to actually',1210,80,[10.67,10.81]);
  KW(t,'learn',1372,186,11.17);
  T(t,'this stuff',1470,76,[11.37,11.53])
 })}}