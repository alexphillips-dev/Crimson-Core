'use strict';

module.exports = ({brush,shadow,grain,a,b,ink,emblem,dark,paper,mid,pale,n,fade,p,l,e,d,r,box,turn,sway,shine,
  star,sky,stars,ridge,wood,lantern,at,cycle}) => {
  const mirror=p('#706897','M-203-33H219L240-64H296V66H241L218 34H-203Z')+
    box('#b7c8f8',-183,-31,390,24)+box(ink,201,-54,31,105)+box(a,266,-66,17,131)+
    box('#b6c5ff',-236,-16,38,35)+e(b,292,0,11,66)+e(ink,294,0,6,51)+
    box(ink,-133,-42,33,86)+box(ink,61,-45,34,91);
  const planets=r(4,i=>at(871+i*280,1018,d(mid,0,0,6)+l(mid,'M0 0H112',2)));
  const journal=p('#b69278','M-141-37Q-74-58 0-29Q85-55 143-34L158 43Q52 19 0 53Q-71 22-160 42Z')+
    l(ink,'M0-27V48M26-13H113M23-2H96M29 12H114M-115-6L-82-23-43 6-99 17Z',3)+
    d(ink,-115,-6,6)+d(ink,-82,-23,6)+d(ink,-43,6,6)+d(ink,-99,17,6);
  return sky('#08091b','#392260','#8ac2f1',943)+stars(341,803)+
    fade(.45,at(1320,294,turn(36,e(shine,0,0,1235,143)+
      l(paper,r(154,()=> 'M'+(n(1600)-800)+' '+(n(180)-90)+'h2'),3))))+
    r(3,i=>cycle('translate','0 0;-443 248',7+i*3,2+i,.32,
      at(1027+i*365,72+i*56,l(pale,'M0 0L143-80',3)+star(0,0,1.2))))+
    ridge(953,184,'#23274c',350)+wood(0,939,1920,159,dark,61)+box(dark,0,927,1920,175)+
    l(ink,'M1081 923L1293 482 1508 923M1293 482V921M1177 724H1406',26)+
    at(1293,482,turn(-34,sway(9,39,mirror))+d(dark,0,0,74)+d(a,0,0,44)+d(ink,0,0,36)+at(0,0,emblem,.71))+
    p(dark,'M0 1014L792 937 1234 900 1920 942V1080H0Z')+brush(981,953,820,54,123,ink)+
    shadow(1366,983,484,77)+p('#50384b','M844 960H1741L1818 1080H754Z')+grain(852,967,830,103,59,b)+planets+
    at(1233,1012,journal,1.23)+lantern(1574,936,2.4)+shadow(1574,1042,142,14);
};
