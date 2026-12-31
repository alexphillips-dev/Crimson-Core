'use strict';

module.exports = ({p,stamp,glow,drift,pulse,low,a,b,ink,dark,paper,gold,n,fade,l,e,d,r,box,turn,amber,sky,stars,hills,wood,skyline,sparks,
  smoke,fire,crowd,burst,at}) => {
  const log = turn(23,box('#602819',-227,-26,454,52)+d('#ca753d',-225,0,26)+d('#53201b',-225,0,16)+
    l('#e66f32','M-188-16H173M-160-7H-59M-27 12H200',4));
  const rafter=stamp('rafter',box('#471d1a',-15,-285,30,285)+
    l('#a14b24','M-10-284V-7M1-232V-175M10-155V-24',3)+e('#e98337',0,-285,15,7));
  const pyre=r(8,i=>at(1079+i*62,861,turn(i*9-31.5,rafter(0,0,.88+(i%4)*.12))))+
    pulse(1.9,l('#ff8429',r(99,()=> 'M'+(1109+n(364))+' '+(827+n(81))+'h'+(4+n(19))),4));
  const ground=fade(.42,p('#612027',r(39,()=> 'M'+(590+n(1450))+' '+(903+n(184))+'l-17 8h95Z')));
  const viewers=stamp('pair',p(dark,'M-98 0L-91-132Q-88-155-55-164L-24-164Q4-155 8-115L20-91 48-120Q73-142 92-103L119 0Z')+
    d(dark,-40,-186,32)+d(dark,65,-136,24)+d(dark,63,-162,9)+
    l('#dc633b','M-15-199Q-4-183-20-167L0-143M85-146Q95-129 82-117L95-103 109-62',4)+
    l('#842831','M-71-156Q-50-134-14-152M51-108L87-110',12));
  return sky(dark,'#302647','#ff7127',877)+stars(158)+
    burst(1533,236,1.2,7,4,b)+burst(778,412,1.16,6,2,a)+burst(1780,339,.6,4,1,paper)+
    hills(653,'#492639',110)+skyline(746,117,ink)+
    wood(0,764,1920,224,dark,47)+hills(781,dark,71)+
    ground+e(amber,1300,898,713,202)+fade(.26,smoke(1301,573,2.55))+
    pyre+at(1290,768,turn(-44,log)+log)+fire(1298,818,2.05)+sparks(1288,508,gold)+
    at(1300,852,log+turn(-46,log))+sparks(1275,696,paper)+
    crowd(622,832,385,15,dark)+crowd(1638,868,290,12,dark)+
    r(39,()=>e(ink,n(1920),962+n(140),n(70)+13,n(16)+3))+
    viewers(833,1084,1.75)+viewers(1757,1089,'-1.36 1.36');
};
