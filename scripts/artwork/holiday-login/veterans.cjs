'use strict';

module.exports = ({shadow,ink,emblem,night,paper,gold,mid,n,fade,p,l,e,d,r,box,turn,tween,stamp,sky,ridge,
  wood,birds,vigil,meadow,stone,at}) => {
  const flag=stamp('flag',l(gold,'M0 0V-415',5)+d(paper,0,-418,8)+
    at(0,-400,tween('skewY','0;4;0;-3;0',7,
      p('#ecdaaa','M0 0Q47-18 88 0T176 0V125Q130 137 88 125T0 125Z')+
      l('#9f3948',r(7,i=>'M0 '+(5+i*19)+'q47-18 88 0t88 0'),9)+box('#123258',0,-7,71,71)+
      l(paper,r(9,j=>r(j%2?5:6,i=>'M'+(5+i*11+j%2*5)+' '+(-1+j*7)+'h3')),3))));
  const wreath=stamp('laurel',r(15,i=>at(0,i*15,turn(i%2?39:-39,e('#427950',0,-24,10,38)+l('#96ad77','M0 0V-52',3))))+l('#316844','M0-34V232',4));
  const bricks=fade(.24,l('#c4d7ed',r(11,i=>'M'+(936+7*i)+' '+(612+18*i)+'h'+(123+n(230))),2));
  return sky('#202749','#f5a872','#fedb91')+birds(1184,125,7)+ridge(749,167,mid)+wood(0,766,1992,112,ink,36)+
    stone(0,745,1920,354,night)+flag(833,790,1.06)+flag(1610,798,.94)+
    p(ink,'M910 841V573L1378 249 1540 409 1558 840Z')+
    p('#384e72','M1378 249V845H1558L1540 409Z')+l(gold,'M910 841V573L1378 249 1540 409',5)+
    bricks+l('#577293','M1384 283L1524 423V816M1403 339V791M1423 351V793',6)+at(1291,538,emblem,3.85)+
    at(987,626,turn(-18,wreath(0,0,.95)))+at(1444,595,turn(12,wreath(0,0)))+shadow(1265,866,519,57)+
    r(3,i=>l(mid,'M'+(906-i*24)+' '+(838+23*i)+'h'+(717+i*48),10))+vigil(1281,949,17)+meadow(1641,1081,299,'#e75c4e')+meadow(588,1093,372,'#d04940');
};
