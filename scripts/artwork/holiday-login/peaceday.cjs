'use strict';

module.exports = ({brush,ink,paper,pale,fade,p,l,e,d,r,box,turn,drift,sway,stamp,shine,sky,moon,mist,hills,
  wood,birds,petals,meadow,at}) => {
  const twig=stamp('olive',l('#277968','M0 0Q129-15 221-162',9)+
    r(7,i=>at(i*28,-Math.round(i*i*2.6)-14,turn(i%2?14:-69,
      p(i%2?'#94bc59':'#62a958','M0 0Q23-56 84-48Q59 7 0 0Z')+d('#164333',9,-14,11)))));
  const bird=p('#f6fdff','M-198 123L-81 28Q-4-64 98-28Q124-106 189-41L235-20 168-9Q134 90 11 87L-164 175Z')+
    p('#c6e3ed','M-18 14Q66-117-48-194L-19-126-61-151-45-101-78-122Z')+
    at(-14,24,sway(9,7,p('#fff8e4','M0 12Q-200-3-238-236L-141-146-152-210-83-118-72-176Q19-101 0 12Z')+
      l('#add5eb','M-216-198L-91-54M-124-166L-53-52M-65-127L-23-51',4)))+
    p('#c0dfeb','M-168 174L-19 61Q66 102 126 42Q97 88 11 88ZM-156 95L-18 30-89 46Z')+
    l('#add5eb','M123-31Q130-57 157-57',4)+d(ink,160,-39,8)+p('#eea346','M182-43L239-20 180-13Z')+at(203,-19,turn(98,twig(0,0,.69)));
  return sky('#197696','#7ccee0','#ffedac')+moon(954,553,151)+fade(.42,e(shine,1258,329,543,379))+mist(417,paper,186,324,32)+
    birds(824,245,6,paper)+birds(1458,576,4,paper)+hills(803,'#5bafa0',183)+hills(953,'#358c7a',132)+
    wood(0,861,1920,116,'#286a62',68)+box('#286a62',0,854,1920,226)+hills(918,'#287971',96)+at(1302,429,drift(34,-34,13,bird),1.27)+
    at(1111,1050,turn(-16,twig(0,0,1.38)))+brush(521,1082,1427,125,177,'#155345')+twig(1480,1059,1.76)+meadow(620,1031,1540,paper)+petals(pale,28);
};
