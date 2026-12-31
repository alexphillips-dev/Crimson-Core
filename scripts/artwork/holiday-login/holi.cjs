'use strict';

module.exports = ({shadow,id,a,b,ink,paper,gold,pale,n,fade,p,l,e,d,r,box,turn,drift,stamp,sky,petals,at,
  landmark}) => {
  const powder=(id,c)=>{
    const fan=stamp('cloud'+id,e(c,0,0,60,42));
    return fade(.7,r(21,()=>fan(n(224)-112,n(152)-91,.22+n(137)/100)))+
      l(c,r(149,()=> 'M'+(n(463)-240)+' '+(n(271)-153)+'h2'),5);
  };
  const clouds=[a,b,gold,'#a468ff','#ef316e'].map((c,i)=>at(882+i*214,374+Math.abs(i-2)*74,
    turn(i*14-28,p(c,'M-110 0Q-30 145 0 306Q-10 122 116 0')+drift(4,41,6+i,powder(i,c)))));
  const dancer=stamp('dancer',d(ink,0,-106,16)+p(ink,'M-42 0L-21-78-56-131-48-135 0-85 45-135 54-131 22-78 33 0Z'));
  return sky('#305869','#e7b39e','#ffdc95',851)+landmark('palace',1281,790,8.79)+clouds.join('')+
    box(ink,0,790,1920,290)+r(28,i=>dancer(475+i*54,817,.57+n(115)/100))+
    p('#632743','M0 993Q1180 846 1920 941V1080H0Z')+r(35,()=>fade(.53,e(n(2)?a:b,729+n(1192),967+n(122),8+n(24),3+n(7))))+
    petals(a,117)+petals(b,97)+r(3,i=>at(1000+i*291,948,
      shadow(0,81,201,41)+p([b,gold,a][i],'M-132 0Q-77-22-28-80Q0-103 51-65L132 0Z')+
      l(pale,r(41,()=> 'M'+(n(123)-61)+' -'+n(40)+'h4'),3)+
      p('#7e3346','M-132 0H132L84 77H-84Z')+l(paper,'M-110 18H110M-91 54H91',6)));
};
