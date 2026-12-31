'use strict';

module.exports = ({shadow,a,b,ink,emblem,dark,paper,gold,n,p,l,d,r,box,radial,sway,pulse,colorRamp,stamp,
  amber,glow,star,sky,stars,sparks,banner,burst,at,landmark}) => {
  const diya=stamp('diya',d(amber,0,0,87)+at(0,0,emblem,1.25));
  const jali=stamp('marble',p('#7c2643','M-83 0V-112Q-81-185 0-223Q81-185 83-112V0Z')+
    l(gold,'M-76 0V-112Q-76-179 0-214Q76-179 76-112V0',5)+
    p(ink,'M-60 0V-112Q-60-168 0-194Q60-168 60-112V0Z'));
  const rangoli=d('#762250',0,0,390)+radial(24,p(a,'M0-163Q-91-273 0-374Q91-273 0-163Z')+
    p(b,'M0-271Q-27-308 0-343Q27-308 0-271Z')+d(paper,0,-245,9))+
    d('#e73b42',0,0,180)+radial(16,d(gold,0,-151,15))+d(ink,0,0,103);
  return sky(dark,'#95143f',a,791)+stars(133)+burst(1660,208,.83,5,2,b)+burst(817,266,1,6,2,gold)+
    landmark('palace',1291,622,8.9)+box(colorRamp('tile','#632041','#24092b'),0,618,1920,462)+
    l('#e88675','M0 695H1920M0 827H1920M0 1024H1920M930 618L282 1080M1474 618L1858 1080',4)+
    r(5,i=>jali(46+166*i,621,1.03))+at(1290,840,rangoli,'1.34 .55')+

    shadow(1290,859,371,91)+r(17,i=>diya(143+115*i,591,.92))+r(5,i=>diya(910+i*192,931+Math.abs(i-2)*37,.98))+
    r(2,i=>at(1290,741,sway(4,7+i,r(5,j=>star((i?1:-1)*(133+j*19),n(153)-87,.49+n(116)/100)))))+
    pulse(4,diya(1290,723,3.78),.83)+sparks(1303,605,gold)+banner(0,-35,1920,201,51,()=>glow(0,3,25));
};
