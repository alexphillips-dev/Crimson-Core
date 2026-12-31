'use strict';

module.exports = ({a,ink,emblem,night,gold,mid,pale,p,l,d,r,box,drift,sway,stamp,amber,glow,sky,moon,water,
  skyline,candle,banner,lantern,bloom,bough,petals,stone,at}) => {
  const cafe = box('#562034',860,136,562,604)+box(ink,837,125,601,32)+
    r(4,i=>at(887+i*131,194,box('#982752',0,0,115,123)+box('#e6aa76',8,13,99,104)+
      l(ink,'M56 13V115M7 41H108M-7 72H125M-7 110H125M19 72V113M39 72V113M78 72V113M98 72V113',5)))+l('#f38c82','M861 161H1420M852 324H1423',6)+
    r(4,i=>at(886+i*131,715,p(ink,'M0 0V-210A55 55 0 0 1 110-210V0Z')+
      box('#ffbc87',12,-208,84,184)+l(ink,'M55-214V-22M0-134H110',7)+d(amber,55,-140,120)))+
    p('#f95670','M843 330H1426L1488 451H773Z')+
    r(6,i=>p('#ffe1b4','M'+(845+i*99)+' 330h48l'+(i*10-57)+' 121h-57Z'))+
    banner(784,448,687,115,17,()=>glow(0,0,24));
  const front = stamp('seat',l('#b67258','M-52-58H52M-35-58L-56 12M38-58L57 12M-75 10V-43H-52M75 10V-43H52',7)+
    box('#cb3c4b',-47,-58,91,21)+candle(0,-58));
  const gondola = p(night,'M-242-87Q-163 10 207-53L246-102Q238 9 90 7L-130 1Q-221 0-242-87')+
    l(gold,'M-230-69Q-152 21 212-45L246-102',5)+l(ink,'M-163-76V-17M-98-137L-201 19',7)+lantern(-164,-94,.85);
  return sky('#310e32','#bf467c','#ffd699')+moon(1577,372,119)+skyline(715,244,mid)+
    water(703,'#b24570',1460,361)+p(ink,'M0 709H1558L1275 882V950H0Z')+cafe+
    l('#b87969','M0 748H1460M686 810H1266M873 713V863M958 713V866',3)+front(893,782)+front(1171,792)+front(1325,769,.63)+
    r(4,i=>at(1004+i*85,861,box('#76344a',-33,-56,66,56)+at(-14,-53,bloom(a))+at(11,-64,bloom(pale)),.85))+
    stone(0,862,1283,91,'#783349')+box('#dfa188',0,865,1290,11)+
    r(3,i=>box(ink,789+i*198,898,31,117)+box('#dfa188',789+i*198,898,31,8))+
    l('#d87674','M1573 104V187',5)+at(1621,914,drift(-87,4,19,gondola))+bough(a)+at(1573,216,sway(7,8,emblem),1.47)+petals('#ff9aba');
};
