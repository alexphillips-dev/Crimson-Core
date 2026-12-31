'use strict';

module.exports = ({stamp,turn,a,ink,emblem,dark,night,paper,gold,n,p,l,d,r,sky,moon,mist,water,birds,vigil,at}) => {
  const cenotaph = p(ink,'M1255 720V668H1295L1328 269H1390L1418 668H1451V720Z')+
    p('#a26853','M1295 668L1328 269H1347L1334 668Z')+l(paper,'M1327 269H1385M1250 668H1452',5)+
    at(1362,539,emblem,1.8);
  // Terraced headland at first light. Rosemary and poppies frame the memorial.
  const hill=p('#644454','M0 466L417 487 492 511 759 555 885 577H0Z')+
    p('#352941','M0 523L514 552 655 583H0Z');
  const cliffs=p('#8f534c','M1591 566L1762 489 1920 456V495L1752 531 1798 553 1675 558 1740 603Z')+
    l('#d88e67','M1527 601L1642 556 1777 550M1697 529L1852 498M1513 635L1751 579',3);
  const plinth=p('#563749','M1242 691H1488L1530 729H1204ZM1188 740H1544V769H1188Z')+
    l('#f7bd88','M1243 693H1480M1204 728H1526M1188 743H1542',4);
  const masonry=l('#ae705b',r(12,i=>'M'+(1327-2.6*i)+' '+(283+i*31)+'h'+(65+i*5)),1.8)+
    l(paper,'M1338 334H1380M1359 307V381',6)+l(gold,'M1336 416H1385M1339 425H1382M1342 434H1379',2);
  const poppy=stamp('poppy',d('#a41335',-10,1,13)+d('#f53a3e',4,-8,14)+d('#ce1a3d',13,4,10)+
    d('#4b1320',1,3,7)+d(night,0,2,4)+d(gold,0,1,2));
  const wreath=r(26,i=>at(1363,637,turn(i*360/26,poppy(0,-39,.58))))+p(ink,'M1346 662L1321 716 1341 704 1350 714 1362 660Z');
  const rosemary=stamp('sprig',l('#354538','M0 0Q14-83 5-166',6)+
    p('#4e6445',r(10,i=>'M7-'+(i*14+12)+'q-23-12-39-48q27 9 39 48q8-36 37-55q-17 41-37 55')));
  const bed=r(19,i=>at(738+i*69,1120,turn(n(88)-43,rosemary(0,0,.3+n(70)/100))))+
    r(29,i=>poppy(729+i*45,1013+n(79),.55+n(118)/100));
  return sky('#192e4b','#f39873','#ffdabe',655)+moon(969,526,139)+
    mist(245,gold,157,280,23)+hill+birds(1125,136,8)+water(581,'#ee9873',915,247)+
    p('#3c2d45','M1920 451L1730 484 1513 599 1618 625 1920 684Z')+
    cliffs+p(night,'M1920 528L1473 644 1143 705 803 895 0 874V1080H1920Z')+
    plinth+cenotaph+masonry+wreath+vigil(1357,758,9)+
    r(15,i=>at(927+i*77,912+n(163),l('#513241','M0 0V-74M-25-52H23',12)+d(a,0,-52,9),1+n(11)/10))+
    bed;
};
