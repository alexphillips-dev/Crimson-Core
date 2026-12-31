'use strict';

// River festival seen from the landing. Light from the prayer lanterns
// turns the paper translucent and leaves broken amber reflections in the bay.
module.exports = ({ink,dark,paper,gold,mid,pale,n,fade,p,l,e,d,r,drift,sway,stamp,amber,glow,sky,stars,ridge,
  water,crowd,at,cycle,colorRamp,pulse,box,turn}) => {
  const shell=colorRamp('silk','#912047','#fb4331','#ffb228');
  const silk=stamp('paper',d(amber,0,0,118)+p(shell,'M-24 21L-35-42Q0-55 35-42L24 21Z')+
    p('#ffce68','M-26-43L-19 21-11 21-18-45ZM19-45L10 19 16 21 25-44Z')+
    e('#852433',0,21,24,8)+e('#ffbc3f',0,22,18,6)+
    l(gold,'M-35-42Q0-55 35-42M-32-38Q0-48 32-38M-24 15Q0 7 24 15',2)+
    l('#c12f32','M-7-21L0-29 7-21 0-12ZM-12-10Q-2-3 11-11',2)+
    d('#fff8b5',0,-21,2)+glow(0,19,32));
  const terrace=stamp('story',box('#341736',-74,-90,148,99)+
    r(5,i=>at(-57+i*28,-70,box('#fb7740',-7,0,16,49)+box('#fff3a5',-4,12,10,18)))+
    l(ink,'M-103 0H105M-90-16H89M-78-21H78',8)+l(gold,'M-98-4H101M-91-19H91',3)+
    p('#1d142c','M-146-125Q-67-89 0-174Q70-90 148-125L111-81H-114Z')+
    l('#ffa547','M-146-125Q-67-89 0-174Q70-90 148-125M-126-98H117',4)+
    d(gold,-113,-70,6)+d(gold,110,-70,6));
  const pagoda = at(1628,702,
    l(ink,'M0-293V-477',9)+l(gold,'M0-438V-481',3)+d(paper,0,-474,6)+
    r(4,i=>terrace(0,-i*115+i*i*6,1.16-i*.18)));
  const house = stamp('house',box('#251733',-56,-51,112,52)+
    l(gold,'M-38-38V-19M-16-38V-19M16-38V-19M38-38V-19',9)+
    p(ink,'M-86-66Q-32-61 0-96Q32-61 86-66L61-49H-62Z')+l('#c16341','M-82-64H84',4));
  const boat=at(1526,931,drift(-136,6,26,
    e('#3f1f39',0,4,181,13)+p('#160e26','M-153-48Q0-18 153-48L95 0H-93Z')+
    p('#902744','M-106-34V-77Q-14-130 72-85V-34Z')+
    box('#ffba52',-92,-74,147,35)+l(ink,'M-70-80V-32M-24-91V-32M22-84V-32',7)+
    l('#ed653e','M-145-43Q0-16 141-43',4)+glow(76,-78,54)+
    fade(.48,l(gold,'M-164 21H103M-122 32H71M-51 43H18',4))));
  const lights=stamp('light',e('#db2846',0,0,29,38)+
    e('#ff8552',0,0,18,36)+e('#fffda9',0,0,8,29)+box(ink,-17,-40,34,8)+box(gold,-11,35,22,5)+
    l('#ec6238','M0 35V71',5)+d(amber,0,0,58));
  const pier=p(dark,'M0 945L838 902 1214 1080H0Z')+
    l('#9a453d','M672 923L824 914 1127 1059M773 963L912 1025M661 990L792 1054',6)+
    crowd(517,945,390,13,ink)+
    p(ink,'M1920 710V1080H1578L1766 967 1819 849Z')+
    l('#33162e','M1596 1072L1900 819M1814 1014V740M1713 1068V811',14)+
    lights(1814,727)+lights(1713,806,.88);
  return sky('#0c1a41','#812859','#ff9f47',752)+stars(119)+ridge(746,157,'#602341')+
    p('#28163b','M0 441L368 556 874 697 1103 662 1208 732 1624 610 1754 664 1920 468V777H0Z')+
    r(14,i=>house(613+i*101,729,.62+n(44)/100))+
    p('#3c1c38','M1378 729L1467 677 1779 681 1839 729Z')+
    l('#f3a34d','M1467 681H1774M1437 703H1804M1492 719H1750',3)+pagoda+
    water(729,mid,1285,375)+
    fade(.51,drift(7,2,5,l('#ff963f',r(74,()=>`M${611+n(1251)} ${730+n(67)}h${12+n(32)}`),3)))+
    fade(.32,l(gold,r(46,()=>`M${1540+n(108)} ${742+n(264)}h${22+n(97)}`),3))+
    r(3,i=>cycle('translate','76 366;0 0;-84 -428',19+i*4,8+i,.28,
      r(19,()=>silk(489+n(1371),n(581),.18+n(43)/100))))+
    at(1330,367,drift(-47,-82,15,sway(5,10,silk(0,0))),2.35)+
    at(1004,294,drift(34,-68,15,silk(0,0)),1.58)+boat+pier+
    at(1895,0,turn(4,l(ink,'M-380 0Q-184 206 39 111M-222 109V133M-70 131V158',7)+
      at(-222,127,sway(6,9,lights(0,40)))+at(-70,150,sway(7,12,lights(0,40)),1.51)));
};
