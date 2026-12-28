{t:14.3,nome:'Mesi, anni: gli girano intorno',tipo:'taglio',vig:.45,
 mov:camera,
 d(t){
  stanza(t,{fx:io(pr(t,14.45,14.9)),dietro(){mesi(t)}});
  muro(arriva(t,16.62,.55),540,900,.36)
 },
 sopra(t){const v={via:16.5};segue(t,()=>{
  T(t,'and over the space of',1100,74,[14.40,14.58,14.70,14.80,15.08],{via:15.6});
  KW(t,'months',1240,164,15.24,v);
  KW(t,'even years',1385,154,15.66,v);
  T(t,'you get this',1485,76,[16.10,16.32,16.52],{via:16.62})
 })}}