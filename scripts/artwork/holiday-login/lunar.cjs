'use strict';

module.exports = ({shadow,grain,a,ink,emblem,dark,paper,gold,p,l,d,r,box,drift,sway,colorRamp,stamp,amber,sky,
  moon,skyline,sparks,banner,crowd,pagoda,at}) => {
  const lamp = stamp('silk',d(amber,0,0,89)+at(0,0,emblem,1.4));
  const head = p('#b42929','M-75-20L-126-120-37-78 4-111 43-45 124-28 147 16 45 22 92 60 3 63-57 28Z')+
    l(gold,'M-78-11L-116-112-28-67 3-102 39-46 124-26M114 2H132M8 19H113',8)+
    d(paper,6,-30,27)+d(ink,11,-31,15)+l(a,'M85 54Q136 184 196 63M99 29Q148 112 216 40',5);
  const arch=stamp('chinatown',box('#b52524',-25,-513,50,535)+p('#642237','M-80 0V-43L-33-88H36L79-44V0Z')+
    l('#ffcb55','M-22-436H23M-22-446H23M-22-93H23M-22-106H23',8));
  const gate=arch(903,904)+arch(1810,904)+
    p(ink,'M749 301Q930 337 1037 267H1675Q1784 332 1920 301L1826 411H874Z')+
    l(gold,'M773 324Q933 348 1037 278H1675Q1804 347 1920 310',6)+
    box('#832735',869,379,977,40)+r(19,i=>box(gold,937+i*47,368,25,15));
  const scale = stamp('dragon',d(gold,0,0,56)+d('#c1282d',0,0,49)+p(a,'M-42 0L0-39 42 0 0 23Z'));
  return sky('#1e0c2b','#d1441b',ink)+moon(1120,415,161)+skyline(821,335,ink)+pagoda(1669,829,1.7)+gate+
    banner(26,-25,2029,454,15,i=>sway(5,5+i*.15,lamp(0,59,1.17)))+
    banner(0,257,1852,200,30,()=>lamp(0,32,.64))+
    box(colorRamp('street','#aa3c32',ink),0,824,1920,256)+grain(279,941,1586,151,142)+
    l(ink,r(14,i=>'M'+(268+i*115)+' 914L'+(-450+i*211)+' 1080'),5)+r(14,i=>at(480+i*67,665-Math.round(Math.cos(i*.5)*61),
      drift(1,24,4.8+i*.09,l(ink,'M0 0V246',8)+scale(0,0))))+
    at(1380,584,drift(0,21,5.9,head+l(gold,'M-63-34L-31-61 7-47M-22 35L57 35 29 47M38-24L63-36M42-6L101-16',5)+
      p(paper,'M82 23L94 44 108 23ZM51 22L66 40 75 22Z')),1.36)+crowd(250,929,1680,104,dark)+sparks(1580,761,gold)+r(5,i=>shadow(812+i*263,1039,152,28)+box(ink,778+i*263,1016,68,22)+lamp(812+i*263,967,1.01));
};
