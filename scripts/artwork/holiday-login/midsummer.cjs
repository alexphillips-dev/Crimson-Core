'use strict';

module.exports = ({brush,shadow,a,b,night,paper,gold,n,p,l,r,box,radial,tween,drift,sway,pulse,stamp,glow,sky,
  moon,mist,hills,wood,bloom,meadow,at}) => {
  const wreath = stamp('wreath',radial(14,at(0,-94,bloom('#ffea88')))+radial(14,at(19,-87,bloom('#ff9493'),.63)));
  const cottage=stamp('cabin',box('#ae322a',-142,-101,284,101)+
    p('#392632','M-166-99L-77-182H122L178-98Z')+l('#f5ce87','M-167-101L-77-182 8-101M-137-100V0M5-98V0M134-96V3',9)+
    box('#502928',-84,-79,39,80)+box(gold,26,-76,82,47)+l('#802b27','M28-51H111M64-75V-26',7));
  const vine=stamp('vine',p('#1c633d','M-13 0Q-69-151 0-226Q75-121 17 5Z')+
    l('#679143','M0-218V13M-25-103L3-59 34-123M-28-150L1-116 22-168',6));
  return sky('#134759','#f7ca6b','#f97766',808)+moon(1582,508,179)+mist(151,paper,107,223,18)+
    hills(714,'#2c724b',229)+hills(833,'#294831',187)+
    wood(0,799,1920,141,'#173925',58)+box('#173925',0,790,1920,82)+cottage(915,804,.91)+cottage(1743,758,.67)+
    brush(561,906,1309,109,121,'#458446')+shadow(1354,857,281,36)+l(night,'M1362 169V850M1059 310H1655',23)+
    l('#4d9760','M1362 179V847M1061 310H1663',13)+
    r(2,i=>at(i?1571:1150,306,sway(i?8:6,6+i,wreath(0,103))))+
    at(1360,228,bloom(a),4)+
    r(5,i=>at(1360,204,tween('skewX','0;4;0;-3;0',6+i*.7,l([a,b,paper,'#ff6163','#9d77eb'][i],`M0 0q${i*42-88} 101 ${i*82-170} 242t${i*60-120} 318`,11))))+
    r(18,i=>vine(919+i*62,1115,.44+n(116)/100))+meadow(354,1016,1048,paper,1.88)+meadow(1280,1051,639,gold,1.61)+
    pulse(3.3,drift(-19,42,6,r(27,()=>glow(671+n(1195),502+n(448),16))));
};
