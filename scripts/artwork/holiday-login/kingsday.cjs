'use strict';

module.exports = ({a,ink,emblem,dark,gold,pale,n,fade,p,l,d,r,box,radial,drift,sway,stamp,glow,sky,mist,water,
  birds,skyline,banner,lantern,crowd,at,landmark}) => {
  const barge=p('#db4b13','M-249-57H254L201-1H-201Z')+
    l(gold,'M-228-33H231M-172-52V-207M176-52V-207',5)+
    banner(-173,-203,349,73,8)+crowd(-166,-66,321,14,dark)+at(0,-137,emblem,.98)+
    l('#da814c','M-288 9H247M-218 22H274',4);
  const cyclepark=stamp('cyclepark',r(2,i=>at(i?103:-103,0,d(ink,0,0,76)+d('#517499',0,0,66)+d(ink,0,0,62)+radial(18,l('#26436a','M0-65V0',3))))+
    l(ink,'M-106 0L-32-92 88-122 103 0M-63-139L0 0 90-114M-104 0H0M82-184L125-157 84-147 88-113M-93-141L-31-149',11)+
    l(a,'M-106 0L-32-92 88-122 103 0M-63-139L0 0 90-114M-104 0H0',6)+d(gold,0,0,13)+glow(105,-130,27));
  return sky('#1263b5','#73c6e5','#ffb243',747)+mist(296,pale,158,161,25)+birds(1104,161,4)+
    skyline(646,112,'#2e445e')+box('#2e445e',0,645,1920,61)+landmark('canal',1236,701,8.22)+water(701,'#4273a1',1198,583)+
    fade(.34,p(ink,'M609 701H1065Q1163 773 1286 791T1390 701H1920V792L1610 759 1328 846 1064 760 732 815Z'))+
    drift(-13,0,7,fade(.43,l('#f6b559',r(24,i=>'M'+(683+i*54)+' 704v'+n(66)),6)))+
    at(1296,874,drift(-149,7,24,sway(1,6,barge)),1.08)+
    banner(0,-71,1920,338,38,()=>sway(8,6,p('#fa6910','M-19 0L0 51 19 0Z')))+
    cyclepark(895,959,.96)+lantern(1714,929,.82)+box(ink,0,1028,1920,52)+r(3,i=>box(ink,763+i*460,952,72,88)+box(gold,763+i*460,952,72,10))+
    l(ink,'M0 932Q445 1028 794 974Q1027 1054 1256 974Q1467 1056 1710 974Q1865 1024 1920 991',13);
};
