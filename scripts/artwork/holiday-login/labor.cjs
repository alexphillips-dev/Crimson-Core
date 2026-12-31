'use strict';

module.exports = ({b,paper,fade,n,d,e,pulse,smoke,colorRamp,turn,a,ink,dark,gold,low,mid,p,l,r,box,tween,drift,stamp,glow,sky,mist,water,skyline,sparks,at,
  landmark}) => {
  const crane=stamp('crane',l(dark,'M-48 0L-13-484H16L57 0M-19-438H19L69 0M-122-334H376V-368H-122ZM-118-365L0-496 375-367M-30-227L34-154-39-67 51 0',14)+
    l(a,'M-121-344H377M-33-380L-54 0',4)+
    r(13,i=>l(low,'M'+(i*37-114)+'-367l20 32 17-32',4))+box('#b85330',-119,-343,64,47)+glow(0,-495,31));
  const cargo=stamp('crate',box('#ab502b',0,0,174,77)+l('#773839',r(12,i=>'M'+(6+i*14)+' 5v67'),5)+l(gold,'M2 3H172',2));
  const bollard=stamp('post',box('#ad662d',-24,-54,48,60)+box(ink,-26,-61,52,11)+
    l(ink,'M-24-38L18-50M-22-21L24-36M-20-5L26-19',9)+l(gold,'M-24-47V0',3));
  const hull=p(colorRamp('hull',ink,'#223340','#782d2c'),'M1090 787H1887L1733 904H1116Z')+
    l(a,'M1090 787H1887M1111 874H1769',4)+l(paper,r(15,i=>'M'+(1150+i*41)+' 813h11'),7)+
    l(dark,'M1121 840H1801M1151 794L1180 899M1752 795L1690 896',5);
  const cabin=box('#e99f66',1735,651,106,134)+box('#653349',1721,642,133,14)+
    l(ink,'M1749 661V682M1770 661V682M1791 661V682M1812 661V682M1831 661V682',12)+
    l(paper,'M1784 640V565M1752 581H1818M1770 602H1801',4)+pulse(2.6,glow(1785,565,17));
  const rail=l('#b0603e','M0 934H1920M0 1005H1920',6)+
    l('#db8738',r(35,i=>'M'+(i*56)+' 1002l50-63'),19)+box(dark,0,1020,1920,60);
  const cab=at(911,298,box('#842e27',-30,0,129,82)+box('#ffba62',-24,6,115,47)+
    l(ink,'M-5 4V58M32 4V58M69 4V58M-39 0H104M-33 80H107',8)+
    l(gold,'M-93 90H117V52M-90 52H116M-89 61H117'+r(7,i=>'M'+(i*32-87)+' 90V54'),3),.86);
  const cables=l('#ffab4f','M785 234L915 54 1264 229M927 73L1154 230M910 91L849 230',3)+
    l(dark,'M911 291L945 724M930 389L966 721M830 741H1021',8);
  return sky('#061722','#e18556','#fdc064')+mist(173,mid,212,225,19)+skyline(662,274,low)+
    landmark('mill',1695,715,3.9)+water(716,'#94534a',1297,437)+crane(918,746,1.41)+crane(1824,741,'-.76 .76')+
    cab+cables+box(dark,0,741,1061,339)+l(low,r(14,i=>'M'+(20+i*76)+' 753v168'),5)+
    at(1378,263,tween('scale','1 1;1 .48;1 1',13,l(ink,'M-43 0V232M43 0V232',7))+
      drift(0,-120.64,13,l(ink,'M-44 232H47',11)+cargo(-87,235)))+
    cabin+hull+
    r(4,i=>cargo(1137+i*176,712))+cargo(1490,632)+box(ink,1036,911,884,169)+rail+bollard(968,933,1.55)+bollard(1573,928,1.27)+l('#ad875c','M979 890Q1009 913 1166 809M1576 888Q1675 904 1797 808',6)+sparks(1050,896,gold);
};
