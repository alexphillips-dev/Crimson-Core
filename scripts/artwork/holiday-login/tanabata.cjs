'use strict';

module.exports = ({brush,a,b,ink,dark,paper,gold,pale,n,fade,p,l,e,r,box,turn,sway,pulse,stamp,shine,glow,
  star,sky,stars,ridge,hills,water,petals,pagoda,at}) => {
  const cane=stamp('bamboo',p('#1f5b52','M-16 0L-7-1034H3L17 0Z')+
    r(8,i=>at(0,-84-i*128,l('#558166','M-18 0H16M0 0Q73-98 169-79',7)+
      p('#268869','M44-39Q30-113 85-171ZM93-69Q111-56 144 16ZM115-76Q203-154 249-118ZM169-78Q221-70 290-2Z'),i%2?1:'-1 1')));
  const cord=l('#40906b','M981 536L1052 498M851 626L981 536M1480 243Q1511 307 1651 241M1665 519L1719 517M1581 677L1726 712',6);
  const slip=(x,y,c)=>at(x,y,sway(8,7+n(5),l(pale,'M0 0V40',3)+box(c,-22,40,44,144)+
    l(ink,'M0 63V79M0 87V143M0 151V159',3)));
  return sky('#071128','#282886','#9661b3',939)+
    at(1283,422,turn(-59,fade(.43,e(shine,0,0,1215,211))+l(paper,r(294,()=> 'M'+(n(1351)-675)+' '+(n(218)-110)+'h1'),2)))+
    stars(233,836)+pulse(6,glow(1086,239,54)+star(1086,239,5))+
    pulse(4,glow(1408,487,78)+star(1408,487,6))+hills(885,'#3e4376',142)+ridge(996,167,ink,383)+water(956,'#271d57',1232,255)+
    p(ink,'M0 1002Q738 824 1069 1021L905 1080H0ZM1481 1080Q1681 958 1920 897V1080Z')+pagoda(1112,961,.66)+
    at(831,1092,turn(12,sway(1,14,cane(0,0))))+at(1796,1080,turn(-9,cane(0,0,1.2)))+
    cord+slip(1052,498,b)+slip(849,626,a)+slip(1480,243,gold)+slip(1665,519,a)+slip(1581,677,b)+petals(paper,18)+brush(739,1082,328,133,56,dark)+brush(1657,1081,265,159,54,dark);
};
