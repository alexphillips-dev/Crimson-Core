'use strict';

module.exports = ({grain,a,ink,dark,paper,gold,mid,n,p,l,d,r,box,sway,stamp,glow,sky,mist,ridge,banner,crowd,
  wheel,at}) => {
  const tent=(x,y,s)=>at(x,y,box('#1c4063',-336,-213,672,213)+
    p('#2277b2','M-371-209L0-435 371-209Z')+p(paper,'M0-435L-267-209H-133ZM0-435L267-209H133Z')+
    r(9,i=>at(i*77-308,-218,p(i%2?paper:a,'M-39 0H39Q0 86-39 0Z')+glow(0,9,27)))+
    r(7,i=>box(gold,-299+i*88,-144,69,144)+l(ink,'M'+(-265+i*88)+'-142V0',5))+
    l(gold,'M0-430V-503',6)+sway(3,6,p(a,'M0-503L123-489 0-450Z')),s);
  const tankard=stamp('stein',l('#8febff','M34-75Q72-98 71-47Q70-20 35-21',9)+
    box('#fea520',-42,-87,79,91)+l('#efffff','M-39-89V4H37V-92M-23-79V-7M22-79V-7',7)+
    r(7,i=>d('#fffad9',i*12-38,-91-n(9),14+n(8))));
  const pretzel=stamp('pretzel',l('#b25c1a','M-42 0Q40-94 61-47Q85 15 0 19T-69-42Q-51-98 44 0',21)+
    l('#f2b875','M-42-4Q40-94 61-47Q85 15 0 19T-69-42Q-51-98 44-3',5));
  return sky('#174d83','#f39659','#fcc984',846)+mist(330,paper,137,280,33)+
    ridge(735,118,mid,336)+wheel(1572,430,1.49)+tent(622,744,.75)+tent(1108,772,1.09)+
    box(ink,0,766,1920,314)+crowd(466,830,1456,93,dark)+
    r(3,j=>at(0,j*82+888,r(3,i=>at(460+i*624,0,box('#965330',0,0,537,36)+
      l(dark,'M31 34V91M509 34V91',22)))))+
    pretzel(1005,924,.84)+pretzel(1251,1016,1.11)+tankard(1423,992,1.16)+tankard(1543,972,.93)+tankard(1814,980,1.32)+
    grain(724,1008,1102,63,68)+banner(0,8,1920,234,37,i=>sway(6,5+i*.05,p(i%2?paper:a,'M-21 0L0 69 21 0Z')))+
    banner(0,0,1920,123,64,()=>glow(0,0,33));
};
