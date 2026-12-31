'use strict';

module.exports = ({a,b,ink,dark,gold,low,fade,p,l,e,d,r,box,turn,sway,stamp,glow,star,sky,stars,skyline,
  banner,petals,crowd,at}) => {
  const feather=stamp('plume',p(b,'M0 0Q-91-96-16-195L-3-186 3-223Q91-123 0 0Z')+
    l(ink,'M0-188V0M-18-66L0-40 31-92M-35-141L0-82 24-136',5)+
    e(a,1,-149,20,38)+e(ink,1,-149,9,22)+star(1,-155,.87));
  const mask=p('#461b58','M-275-86Q-160-149 0-67Q162-149 275-86Q214 118 75 73L0 155-75 73Q-214 118-275-86Z')+
    l(gold,'M-275-86Q-160-149 0-67Q162-149 275-86Q214 118 75 73L0 155-75 73Q-214 118-275-86Z',9)+
    r(2,i=>at(0,0,p(gold,'M44 21Q110-84 211-39Q137 63 44 21Z')+
      p(ink,'M62 15Q126-57 191-33Q140 43 62 15Z')+l(a,'M66 40Q163 67 217-19',7),i?'-1 1':1))+
    d(gold,0,-31,38)+d(a,0,-31,27)+star(0,-34,2);
  const gems = stamp('gem',p(gold,'M-12-9L0-26 12-9V9L0 26-12 9Z')+
    p(b,'M-8-7L0-19 8-7V7L0 19-8 7Z')+star(0,-6,.58));
  const pearls=r(2,i=>at(0,0,l(gold,'M29 106Q144 253 250-22M11 126Q120 277 244 21',4)+
    r(7,j=>gems(48+j*25,141-Math.round((j-1)*(j-5)*4),.72)),i?1:'-1 1'));
  return sky(dark,'#a13366',low)+stars(111)+skyline(832,315,ink)+
    r(5,i=>at(1280,912,fade(.15,sway(11,13+i,turn(i*37-74,p(i%2?a:b,'M0 0L-125-1257 125-1257Z'))))))+
    at(1310,555,sway(3,8,r(13,i=>turn(i*15-90,feather(0,-108,1.42)))+pearls+mask))+
    crowd(651,872,1264,49,dark)+box(dark,0,872,1920,208)+petals(gold,102)+petals(b,53)+
    r(3,i=>banner(98,785+i*57,1881,191,47,()=>glow(0,0,31)));
};
