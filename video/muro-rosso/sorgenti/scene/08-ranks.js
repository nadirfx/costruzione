{t:12.5,nome:'I gradini della carriera',tipo:'taglio',vig:.6,
 mov(t){return{z:lerp(1.5,1.03,eo5(pr(t,12.5,13.0)))+.07*eo(pr(t,13.7,14.0)),cx:540,cy:1050,dx:0,dy:0}},
 d(t){
  scala(t);lampo(t,12.5,.25)
 },
 sopra(t){
  T(t,'or you join a company',400,80,[12.3,12.3,12.3,12.53,12.59],{gr:13.2});
  T(t,'and work through the',500,76,[13.04,13.23,13.49,13.65]);
  KW(t,'ranks',690,220,13.78)
 }}