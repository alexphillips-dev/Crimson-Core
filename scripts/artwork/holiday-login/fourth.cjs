'use strict';

module.exports = ({gold,n,stamp,fade,glow,pulse,e,d,sway,a,b,ink,dark,paper,p,l,r,box,drift,sky,stars,mist,water,skyline,banner,boat,burst,at}) => {
  const rig=stamp('rigging',l('#b7a0ad','M-66-11L0-269 70-6M-70-83H68M-55-165H55M-45-242H43',2)+
    r(3,i=>at(0,-84*i,l('#975f68','M-51-58L-62 2M-19-60L-25-4M21-61L25-4M53-58L59 3',2)+
      p('#d49c8c','M-69-58Q-41-63-32-60L-43-4-74 2Z'),1-i*.13)));
  const ensign=sway(5,4,p('#e9414b','M0 0C38-15 59 12 101 0L97 52C57 66 38 34 0 53Z')+
    l(paper,r(5,i=>'M0 '+(i*8+7)+'c35-14 60 14 98 0'),4)+box(ink,0,-3,39,30)+
    l(paper,r(4,i=>'M'+(5+i*9)+' 3v4m0 5v3m0 4v4'),4));
  const vessel = l('#978289','M-303-80L-163-305-10-380 138-301 346-119 256-54M240-75L346-119',3)+at(-10,-381,ensign,.83)+p(ink,'M-299-80Q60-54 309-100L247 0H-207Z')+
    l(paper,'M-278-69Q0-39 300-82M-168-61V-279M-10-65V-374M138-77V-300',6)+
    l(b,r(12,i=>'M'+(i*39-223)+'-34h16'),7)+
    r(3,i=>at(i*149-164,-93,box('#781d3d',-5,-189,10,203)+r(3,k=>at(0,-k*84,p(i===1?paper:'#dbc8ca','M-69-58Q0-71 61-57L73 8Q13-9-74 2Z'),1-k*.13))+rig(0,2),i===1?1.1:.82));
  const wash=fade(.51,drift(23,2,5,l(b,r(65,()=> 'M'+(1001+n(662))+' '+(889+n(53))+'h'+(4+n(38))),3)));
  const quay=r(4,i=>at(645+i*385,1003,l(dark,'M0 0V-150M-36-151H36M0-189V-172',9)+
    p(ink,'M-37-153L0-181 37-153 22-97H-22Z')+glow(0,-126,53)+box(gold,-16,-151,32,44)+l(ink,'M0-150V-106',4),.75));
  return sky('#020722','#202257','#ae4468')+stars(101,443)+
    glow(1006,287,63)+glow(1463,354,75)+burst(1006,287,1.61,5,2,a)+burst(1463,354,2.01,7,4,b)+burst(1793,207,.59,4,1,paper)+
    mist(246,b,63,195,22)+skyline(743,227,ink,33)+water(727,'#6d3167',1429,352)+
    wash+at(1289,887,drift(57,-3,17,vessel))+boat(1761,792,.61)+
    l(ink,'M0 968H1920M0 993H1920',9)+r(11,i=>box(dark,i*193,931,13,152))+
    quay+banner(673,34,1207,187,23,i=>p([a,b,paper][i%3],'M-16 0L0 57 16 0Z'));
};
