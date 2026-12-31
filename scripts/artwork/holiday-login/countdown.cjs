'use strict';

module.exports = ({b,ink,emblem,dark,night,gold,p,l,d,r,box,turn,radial,tween,spin,sway,stamp,amber,sky,stars,
  skyline,burst,at}) => {
  // The mechanism sits inside the tower, in front of the New Year's skyline.
  const brass='#d08847';
  const bezel=radial(8,at(0,-361,box('#4e2534',-23,-22,46,46)+d(gold,0,0,13)+l('#642939','M-8 0H8',5)));
  const rivet=stamp('rivet',d('#652838',0,0,10)+d(brass,-2,-1,6));
  const gear=stamp('gear',radial(20,box('#bc782f',-13,-192,26,38))+
    d('#a15c2b',0,0,171)+d('#3a1732',0,0,146)+radial(8,box('#bc782f',-10,-152,20,147))+
    radial(10,rivet(0,-159))+l(gold,'M-132-87Q-64-184 74-139',3)+d(gold,0,0,37)+d(ink,0,0,21));
  return sky('#090717','#452660','#f75b78')+stars(122,591)+burst(921,372,.92,6,3,gold)+burst(1747,308,1.4,8,1,b)+
    box(ink,0,806,1920,274)+skyline(806,324,ink,24)+skyline(1080,271,night,21)+
    p(dark,'M0 0H1920V145H1880V0H1701L1384 188H1080L835 0V1080H0ZM1920 0H1867V1080H1920Z')+
    l('#794333','M840 0L1308 226 1789 0M797 995L1310 657 1873 1002M1203 0V726M1418 0V726',45)+
    r(2,i=>r(12,k=>rivet(1203+215*i,29+k*57)))+at(1310,437,bezel+d(amber,0,0,494)+d('#3e1b3a',0,0,357)+d(brass,0,0,344)+d(gold,0,0,336)+d(night,0,0,325)+radial(48,box(gold,-3,-322,6,11))+at(0,0,emblem,8.49))+
    l('#69353a','M1210 700V1028M1410 700V1028',7)+r(2,i=>box(gold,1197+i*201,824,26,118))+
    at(1310,715,sway(12,4,l(gold,'M0 0V256',16)+d('#904323',0,241,67)+d(gold,0,241,55)+d(amber,0,230,68)))+
    at(932,801,spin(58,gear(0,0)))+at(1657,733,spin(43,gear(0,0,.78)))+
    at(1788,982,tween('rotate','0;-360',43,turn(7.5,gear(0,0,.78))))+
    p(night,'M0 977L1045 1033H1920V1080H0Z')+l(brass,'M653 1038H1920M691 1055H1920',6);
};
