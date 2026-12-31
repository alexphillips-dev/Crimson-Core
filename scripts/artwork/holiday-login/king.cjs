'use strict';

module.exports = ({a,r,d,paper,gold,stamp,n,glow,pulse,flock,b,ink,emblem,dark,night,fade,p,l,box,drift,sky,moon,mist,wood,water,birds,crowd,at}) => {
  const obelisk=p('#ddd2b4','M1270 584L1280 177 1300 129 1320 177 1330 584Z')+
    p('#a18168','M1300 129L1320 177 1330 584H1300Z');
  // The Reflecting Pool leads from the steps to a wreath of flags.
  const staff=stamp('flag',l('#e5c591','M0 0V-45',2)+d(gold,0,-46,2.5)+
    p('#9c3947','M1-44Q7-49 20-44V-30Q12-34 1-30Z')+l(paper,'M1-40Q8-44 20-40M1-36Q8-40 20-36',1.4)+box(ink,0,-44,9,7));
  const lawn=p('#554337','M911 577Q1276 475 1692 575L1681 603H900Z')+
    r(17,i=>staff(1090+i*26,544+Math.round((i-8)**2*.51),.82));
  const faces=stamp('marchers',p(dark,'M-65 0V-86L-53-103-46-167-36-169-40-92-22-113 4-117 37-99 47-73 64-72 97-118 109-109 74-43 39-38 32 0Z')+
    d(dark,2,-134,23)+l('#974d46','M-62-82L-48-100-42-164M-17-146Q-5-166 17-149',3)+
    l(dark,'M-42-142V-227M82-135V-224',6)+box('#c88850',-56,-243,157,82)+
    box('#eacda6',-52,-239,149,73)+at(17,-201,emblem,.84));
  const paving=fade(.6,l('#80505a',r(12,i=>'M0 '+(669+i*i*3)+'H'+(1044-i*i*3)+'M'+(1515+i*i*3)+' '+(669+i*i*3)+'H1920'),2));
  const edges=r(8,i=>glow(1105-i*i*10,608+i*i*9.5,7+i*2)+glow(1462+i*i*9.8,608+i*i*9.5,7+i*2));
  return sky('#765074','#ffcb72','#fff2cb',638)+moon(1081,406,177)+mist(225,b,130,260,22)+
    fade(.34,l('#a36861','M1282 197H1321M1278 222H1320',3))+birds(1378,217,8)+obelisk+wood(0,602,2080,95,ink,51)+lawn+fade(.5,l(ink,r(18,i=>'M'+(1279-i*.42)+' '+(178+i*19)+'h'+(40+i*.84)),1.2))+
    box(ink,0,598,1920,482)+water(605,'#ffac4d',1217,253)+
    p(night,'M0 597L1112 602 609 1080H0ZM1920 603H1450L1910 1080H1920Z')+
    l('#f6c383','M1107 610L608 1080M1454 606L1914 1080',7)+
    fade(.5,p('#dbb483','M1284 607H1325L1322 832 1300 921 1286 848Z'))+
    paving+edges+crowd(512,605,1314,111,dark)+crowd(727,751,201,11,ink)+crowd(1609,755,322,13,ink)+
    faces(1757,1090,1.56)+faces(556,1090,1.22)+crowd(1611,1092,337,8,dark)+crowd(335,1088,499,11,dark)+
    at(1073,211,drift(92,-44,16,emblem),1.71);
};
