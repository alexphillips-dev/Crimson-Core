'use strict';

module.exports = ({brush,shadow,ink,emblem,motif,dark,mid,pale,n,fade,p,l,e,d,r,drift,pulse,stamp,amber,shine,
  sky,moon,mist,hills,at,landmark}) => {
  const tomb=stamp('grave',p(dark,'M-39 0V-109Q0-161 42-109V0Z')+l(mid,'M-37-3V-109Q-6-143 20-130M0-95V-42M-17-82H18',5));
  const branch=stamp('tree',p(dark,'M-108 30L-21-218-92-415-196-437-274-598-193-489-98-460-127-609-244-688-124-652-123-755-91-598-14-425 32-592-13-719 54-626 177-852 117-605 257-714 73-512 31-326 133-430 196-415 329-561 206-366 133-380 41-232 81 40Z'));
  const fence=stamp('iron',l(dark,'M0 0V-72M-20-17H21M-20-46H21',5)+p(dark,'M0-91L-10-68H10Z'));
  const ghost=stamp('spirit',p(pale,'M-37 48V-27Q0-89 37-27V48L19 32 3 50-12 32Z')+
    e(ink,-9,-15,4,11)+e(ink,13,-15,4,11)+d(ink,4,13,8));
  return sky('#090815','#9a53b6','#f38449',933)+moon(1430,324,281)+
    mist(223,ink,166,284,22)+drift(-131,-64,17,r(9,i=>at(1114+i*67,175+n(157),motif,1.52+n(16)/10)))+
    hills(779,'#502752',163)+landmark('castle',1284,762,8.38)+
    p(ink,'M0 731L862 709 1214 758 1645 732 1920 678V1080H0Z')+
    p('#673568','M1265 736Q1559 800 1167 838T1677 1080H1285Q768 880 1122 831T1242 749Z')+
    branch(826,907,1.06)+branch(1920,881,'-.9 .93')+
    r(9,i=>tomb(i<5?643+i*95:1057+i*98,849+n(175),.61+n(112)/100))+
    fade(.4,drift(113,-12,11,e(shine,1370,839,900,96)))+
    r(15,i=>fence(523+i*40,1047))+brush(628,1076,419,78,51,dark)+shadow(1624,976,169,24)+
    fade(.49,drift(73,-39,13,ghost(968,547,1.19)))+pulse(3.8,d(amber,1267,716,119))+
    at(1620,918,emblem,2.3)+pulse(7,d(amber,1619,913,113));
};
