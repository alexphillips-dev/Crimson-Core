'use strict';

module.exports = ({grain,a,b,ink,dark,paper,gold,low,n,fade,p,l,e,d,r,box,stamp,haze,amber,glow,sky,stars,
  skyline,banner,crowd,wheel,burst,at}) => {
  const canopy=stamp('canopy',p('#c82d52','M-155-108L0-234 155-108V0H-155Z')+
    p(paper,'M0-234L-105-108H-38ZM0-234L38-108H105Z')+box(ink,-141,-102,282,102)+
    r(9,i=>d(i%2?b:gold,-132+i*33,-103,17))+l(gold,'M0-229V-291',4)+
    p(a,'M0-291L59-272 0-261Z')+d(amber,0,-61,107));
  const kiosk=stamp('candy',box('#c53661',-103,-136,206,136)+box(ink,-92,-125,184,85)+
    r(5,i=>at(i*37-74,-64,l(gold,'M0 0V-22',3)+d(i%2?a:b,0,-29,16)))+
    p(paper,'M-124-135L-86-204H86L124-135Z')+r(5,i=>box('#a52348',-91+i*41,-204,22,75))+
    box(gold,-114,-50,228,12)+d(dark,-65,1,28)+d(dark,65,1,28)+d(gold,-65,1,9)+d(gold,65,1,9));
  return sky('#130f46','#b8397b','#fc8155',855)+stars(167)+burst(1724,327,.86,5,2,a)+
    skyline(783,230,low)+wheel(1210,442,1.65)+box(ink,0,783,1920,297)+
    r(4,i=>canopy(560+i*308,785,.91))+canopy(1715,822,1.36)+
    banner(0,65,1920,181,37)+crowd(230,869,1690,84,dark)+
    p(dark,'M0 864H1920V1080H0Z')+r(36,()=>fade(.27,e(haze,n(1920),928+n(140),9+n(15),32+n(113))))+
    kiosk(1564,969,1.38)+kiosk(826,933,.84)+grain(549,933,1308,113,101,b)+banner(0,0,1920,84,44,()=>glow(0,0,31));
};
