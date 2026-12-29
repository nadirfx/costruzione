{t:5.12,nome:'Il muro si chiude',tipo:'taglio',vig:.45,
 mov:camera,
 d(t){
  stanza(t);
  muro(arriva(t,6.77,1.0),540,900,.42)
 },
 sopra(t){segue(t,()=>{
  T(t,'And this knowledge',1120,84,[5.21,5.29,5.45]);
  T(t,'is behind a',1230,84,[6.03,6.13,6.69])
 })}}