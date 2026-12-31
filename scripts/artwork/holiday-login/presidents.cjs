'use strict';

module.exports = ({brush,b,ink,dark,paper,mid,n,fade,p,l,e,d,r,box,pulse,stamp,amber,sky,moon,stars,mist,
  hills,birds,stone,landmark}) => {
  const lamp=stamp('post',l(ink,'M0 0V-255',13)+box(dark,-16,-297,32,45)+
    box(paper,-10,-289,20,28)+p(dark,'M-24-297L0-318 24-297Z')+d(amber,0,-279,76));
  const oak=stamp('oak',r(21,()=>d(n(2)?ink:dark,n(155)-77,n(137)-249,25+n(50)))+
    p(dark,'M-35 0L-11-116-58-186 0-131 44-188 9-116 23 0Z'));
  const cloud=fade(.39,e(amber,1509,712,364,91));
  return sky('#060e30','#a85252','#ffca7c')+stars(78,243)+moon(1554,404,257)+
    mist(94,b,124,274,16)+birds(943,134,7)+hills(601,mid,106)+
    landmark('capitol',1250,730,8.88)+stone(0,730,1920,357,'#251c34')+
    p(dark,'M0 737H1031L441 1080H0ZM1920 733H1517L1920 1047Z')+
    cloud+r(6,i=>oak(387+i*114,795,.66+n(91)/100))+oak(1843,845,1.43)+
    l('#db9e74',r(14,i=>'M'+(1008-34*i)+' '+(730+23*i)+'h'+(557+i*67)),4)+
    r(5,i=>lamp(998-i*99,750+i*61,.38+i*.18)+lamp(1568+i*78,750+i*61,.38+i*.18))+
    l('#76504c','M1051 735L545 1080M1474 735L1834 1080',9)+r(2,i=>p(ink,i?'M1770 967L1920 859V1080H1855Z':'M0 882L606 944 723 1080H0Z'))+
    brush(1619,992,398,143,113,'#102333')+brush(40,948,607,105,98,'#17263e')+
    p(ink,'M0 897L569 963 1210 1080H0Z')+pulse(4,e(amber,1289,722,421,67));
};
