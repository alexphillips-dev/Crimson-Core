'use strict';

module.exports = ({shadow,grain,a,ink,emblem,dark,paper,gold,pale,fade,p,l,e,r,box,colorRamp,stamp,glow,sky,
  stars,snow,banner,lantern,at}) => {
  const colorRampStore=colorRamp('display','#ffb345','#742a3b');
  const pane=stamp('glass',p(pale,'M-169-301H-103L-163-166ZM-160-120L-58-301H-32L-146-113ZM18-27L136-283H150L39-29Z'));
  const shop=stamp('shop',box('#62414b',-194,-669,388,666)+
    box(ink,-181,-321,357,321)+box(colorRampStore,-166,-303,322,299)+
    r(3,i=>box(ink,-166+i*115,-607,92,161)+box('#f39c55',-155+i*115,-587,71,121)+
      l(ink,'M'+(-120+i*115)+'-588v129',6))+
    p(a,'M-211-313L-173-413H173L211-313Z')+
    r(10,i=>at(-190+42*i,-313,p(i%2?paper:a,'M-21 0H21Q0 68-21 0Z')))+
    l(paper,'M-192-660H190M-182-416H172',13)+box(ink,-154,-105,297,106)+at(4,-164,emblem,1.62)+
    r(2,i=>at(i?-122:122,-31,p('#296463','M-29 0L-21-41H-35L-10-87H-25L0-152 26-83H11L39-41H24L35 0Z')+
      l(gold,'M-11-95L21-84M-17-69L29-49M-31-27L28-11',4)))+
    fade(.21,pane(0,0))+l(ink,'M-92-300V0M92-300V0',11));
  return sky('#153161','#7d6791','#d48579')+stars(124)+
    r(5,i=>shop(224+389*i,737,1.01))+p('#a7b9d1','M0 741Q1002 716 1920 746V1080H0Z')+
    banner(0,4,1920,266,59,()=>glow(0,0,36))+box(ink,1021,347,17,491)+lantern(1029,319,2.13)+
    grain(536,764,1290,319,117,ink)+shadow(1069,843,181,15)+box(dark,992,822,77,22)+shadow(1372,952,331,71)+at(1266,822,emblem,3.42)+at(1496,870,emblem,2.44)+
    l('#8a4929','M1118 957H1635Q1684 949 1678 910M1163 914V957M1564 914V957M1101 914H1636',17)+
    l('#be7a4a','M1678 919Q1773 1053 1909 976',7)+
    p(pale,'M0 1090Q740 936 1060 1058Q1364 1111 1920 997V1090Z')+
    r(9,i=>e('#778ca9',832-i*37+(i%2?34:-4),859+i*21,18,10))+snow();
};
