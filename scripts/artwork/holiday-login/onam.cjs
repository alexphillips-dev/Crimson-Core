'use strict';

module.exports = ({brush,shadow,grain,a,ink,paper,gold,n,p,l,d,r,box,turn,radial,drift,sway,pulse,colorRamp,
  stamp,amber,sky,moon,hills,water,birds,bloom,petals,at}) => {
  const palm=stamp('coconut',p(ink,'M-27 0Q39-215-14-404Q63-302 18 0Z')+
    at(-9,-399,sway(3,8,r(7,i=>turn(i*39-110,p('#103632','M0 0Q-47-84-133-70L-103-79-125-89-74-83-85-95Q-8-82 0 0Z'))))));
  const houseboat=p(ink,'M-311-48Q-174-21 274-49L317-99 268-12H-265Z')+
    p('#b76527','M-221-43V-128Q-166-232-28-157Q112-165 158-118V-43Z')+
    r(7,i=>box(ink,-198+i*47,-111,39,69)+box(gold,-194+i*47,-107,30,49))+
    l('#f8cd76','M-225-120Q-165-243-28-154Q117-167 163-116M-253-21H261',6);
  const flowers=d('#bb4718',0,0,437)+radial(30,p(a,'M0-434Q77-348 0-167Q-77-348 0-434Z')+
    d('#932a20',0,-334,29)+d(paper,0,-339,18))+at(0,0,radial(16,p('#fcec85','M0 0Q-102-92 0-249Q102-92 0 0Z')+
    d('#ce414d',0,-186,23)))+d('#e25c1b',0,0,117)+at(0,0,bloom(gold),4.8);
  const rail=r(19,i=>at(633+i*71,685,box('#663223',-15,-38,30,48)+
    d('#ffc357',0,-46,13)+at(0,-45,bloom('#f66f26'),.74)));
  const brassLamp=stamp('vilakku',p('#c96425','M-62 0L-56-19-22-31-9-143Q-51-151-74-189H74Q53-150 12-143L28-31 56-19 66 0Z')+
    l(gold,'M-74-193H74M-58-179H58M-13-156V-40M-33-29H33M-63-7H64',7)+
    r(3,i=>at(i*51-51,-194,p(paper,'M0 0Q-26-16 0-67Q26-16 0 0Z')+d(amber,0,-17,74))));
  return sky('#0b716c','#6dc783','#ffbf52',529)+moon(1136,299,122)+birds(1237,161,6)+
    hills(489,'#375d3a',87)+r(14,i=>palm(608+i*105,497,.24+n(23)/100))+
    brush(716,514,1206,58,135,'#183823')+water(498,'#248572',1190)+at(1290,614,drift(172,0,33,houseboat))+
    rail+box(colorRamp('terrace','#934121','#3d1b21'),0,671,1920,409)+
    l('#542120','M0 738H1920M0 845H1920M0 971H1920M926 671L167 1080M1520 671L1831 1080',7)+grain(588,707,1318,349,132)+at(1284,867,flowers,'1.28 .44')+palm(1853,687,1.5)+shadow(818,781,131,33)+shadow(1777,782,161,31)+brassLamp(817,773,1.24)+brassLamp(1779,773,1.3)+
    r(2,i=>at(i?1788:818,763,pulse(3+i,d(amber,0,-257,138),.41)))+petals(gold,61);
};
