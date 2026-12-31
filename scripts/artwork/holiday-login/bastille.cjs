'use strict';

module.exports = ({grain,a,ink,dark,paper,gold,fade,p,l,d,r,drift,sway,stamp,sky,stars,skyline,banner,lantern,
  crowd,burst,at,landmark}) => {
  const lamp=stamp('lamppost',l(ink,'M0 0V-321M-51-262Q0-346 51-262',12)+
    lantern(-48,-265,1.35)+lantern(48,-265,1.35)+d(gold,0,-320,11));
  return sky('#0d1537','#32468e','#d54d60',802)+stars(127)+
    at(1320,175,sway(32,24,fade(.24,p('#87dfff','M0 0L-900-523-878-216ZM0 0L889-558 849-212Z'))))+
    burst(987,329,.88,6,3,paper)+burst(1700,242,1.32,7.9,3,a)+
    skyline(789,82,ink,41)+landmark('paris',1320,789,9.6)+
    p('#282344','M0 789H1920V1080H0Z')+p('#492d4a','M1188 789H1416L1852 1080H699Z')+
    l('#cf644f','M1188 789L699 1080M1416 789L1852 1080',5)+
    r(5,i=>lamp(1113-i*98,791+i*i*14,.33+i*.26)+lamp(1488+i*92,791+i*i*14,.33+i*.26))+
    grain(668,801,1233,285,134,'#e79d62')+
    r(8,i=>l('#705162','M'+(1158-54*i)+' '+(809+i*i*5)+'h'+(264+112*i),3))+
    crowd(801,872,400,26,dark)+crowd(1430,868,430,24,dark)+
    at(1752,1034,drift(2,0,14,l(dark,'M-99 36H101M-99 36L-124-95M101 36L119-93',8)+p(ink,'M-132-112H128L108-81H-109Z')+
      r(3,i=>at(-66+i*62,-101,p(['#1b40bc',paper,'#b81f37'][i],'M-31 0V87L31 89V0Z')))))+
    banner(0,-57,1920,301,43,i=>sway(4,6,p(['#2147b4',paper,'#cc3240'][i%3],'M-16 0V44L16 46V0Z')));
};
