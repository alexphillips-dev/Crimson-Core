'use strict';

module.exports = ({fade,glow,stamp,e,n,d,drift,pulse,paper,colorRamp,a,b,ink,dark,night,gold,mid,p,l,r,box,sky,moon,mist,water,birds,skyline,lantern,boat,wheel,
  at}) => {
  // A weathered boardwalk and its reflections sit in front of the winter fair.
  const trestle=stamp('trestle',l(ink,'M0 0V66M0 41L55 0 104 41M105 0V59',9)+l('#d07b58','M-4 5V58M102 6V57',2));
  const pier=r(7,i=>trestle(1169+i*105,729))+
    l(ink,'M1146 680H1920M1146 668H1920'+r(40,i=>'M'+(1150+i*20)+' 665v49'),4)+
    r(11,i=>glow(1153+i*76,663,21))+l(paper,'M1160 703H1920',3);
  const rope=stamp('mooring',box(dark,-15,-105,31,173)+e('#986653',0,-104,16,6)+
    l('#5c4250','M-16-59H18M-16-53H17M-16-47H17M-16-41H17',4)+l(ink,'M-9-35V51M7-85V-60',3));
  const deck=p(colorRamp('boards','#704054',night,dark),'M0 729L1125 990 1110 1020 1430 1080H0Z')+
    l(dark,r(18,i=>'M'+(i*62)+' '+(731+i*14.4)+'L'+(i*62-470)+' 1080'),6)+
    l('#e08a66','M688 892L1120 992M1107 1020L1204 1038',4);
  const tide=fade(.54,drift(11,2,6,r(8,i=>l(i%2?gold:b,r(12,()=> 'M'+(1190+i*98+n(39))+' '+(769+n(160))+'h'+(n(31)+2)),3))));
  const gulls=drift(-55,7,13,l(ink,'M1560 244q16-10 26 3q11-20 29-17M1627 173q16-12 29 3q10-17 30-15',5));
  return sky('#57275a','#ed9761','#ffdda3',774)+moon(1045,560,163)+mist(195,'#ffd597',75,211,18)+
    skyline(706,167,mid,21)+birds(1095,206,8)+water(706,'#eeb891',1052,347)+
    tide+gulls+p(ink,'M1160 702H1920V737H1160Z')+wheel(1420,492,.95)+
    r(6,i=>at(1631+i*59,702,box(ink,-25,-77,50,77)+p(i%2?gold:b,'M-34-74L0-108 34-74Z')+box(a,-18,-49,36,32)+l(ink,'M0-52V-11M-20-32H21',4)+pulse(4.3,d(paper,0,-59,4))))+
    pier+boat(1075,769,.73)+boat(1340,905,1.19)+
    deck+rope(818,920,1.4)+rope(421,834,1.81)+rope(1071,990,.82)+
    l(night,'M0 632Q568 814 818 842Q971 941 1074 944',12)+lantern(1074,896,1.23);
};
