'use strict';

module.exports = ({shadow,grain,ink,motif,gold,pale,n,p,l,e,r,box,turn,colorRamp,stamp,sky,moon,hills,wood,
  birds,smoke,candle,bough,petals,at}) => {
  const pumpkin = stamp('squash',p('#63714e','M-4-34Q-5-66 17-58L7-32Z')+
    r(5,i=>e(['#a43524','#c54a18','#de5727','#ff9140','#ffa843'][i],(i-2)*21,0,30,45))+
    l('#feca79','M43-37Q71 3 43 37',4));
  const plank = '#42212a';
  return sky('#353957','#ff8653','#fff2a4',800)+moon(1390,456,141)+hills(563,'#be5034',155)+
    hills(614,'#7a3532',71)+wood(560,735,1450,295,ink,48)+birds(938,318,6)+
    bough('#ec5229')+petals(gold)+r(4,i=>box(plank,130+i*513,0,26,775))+
    box(plank,0,225,1920,21)+box(plank,0,745,1920,51)+
    box(colorRamp('table','#83332c',ink),0,796,1920,284)+
    l(ink,'M0 857H1920M0 943H1920M0 1048H1920',4)+
    grain(561,829,1301,217,162,'#ffb052')+p('#98243b','M1143 791H1612L1861 1080H922Z')+
    l('#cd996d','M1146 797L949 1080M1183 803L991 1080M1573 800L1768 1080M1608 800L1814 1080',7)+shadow(1345,905,561,83)+pumpkin(977,773,2.24)+pumpkin(1123,825,1.39)+
    e(pale,1422,902,227,32)+p('#873420','M1221 814L1265 913H1581L1625 814Z')+
    e(gold,1422,814,205,60)+r(6,i=>l('#ac5623','M'+(1270+i*51)+' 797l44 38',16))+
    smoke(1428,772,1.23)+smoke(1374,776,.77)+l('#903e1c',r(14,i=>'M'+(1263+i*24)+' 858v31'),5)+
    r(7,i=>at(959+i*99,975+n(103),turn(n(360),motif),.51+n(61)/100))+
    candle(1740,835,4.5)+candle(1811,848,3.3);
};
