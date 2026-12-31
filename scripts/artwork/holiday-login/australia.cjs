'use strict';

module.exports = ({brush,grain,ink,dark,paper,gold,pale,n,fade,p,l,r,box,drift,sway,glow,sky,moon,mist,water,
  birds,skyline,lantern,boat,at,landmark}) => {
  const ferry=p('#21353d','M-180-42H175L131 0H-148Z')+
    box(gold,-129,-92,255,50)+box('#187151',-73,-145,146,54)+box(paper,-84,-151,167,7)+
    r(2,i=>box(pale,-147,-49-i*49,293,11))+r(12,i=>box(ink,-114+i*20,-84,13,25))+
    r(6,i=>box(pale,-56+i*20,-133,12,21))+glow(132,-54,29)+l(pale,'M-261 1H166M-370 9H0M-274 24H83',4);
  const wharf=box(ink,0,970,1920,120)+l('#4a2e3d','M55 997H1920M0 1036H1920',6)+
    grain(410,981,1477,110,63,'#996c56')+r(4,i=>at(818+i*342,983,
      box('#352a30',-37,-104,74,111)+box('#b06c43',-41,-107,82,16)+l('#986c48','M-31-55H35M-23-24H38M-36-1L-18-16',4)))+
    l('#865740','M820 919q163 111 342 0q163 111 342 0q162 112 342 0',9);
  const wake=fade(.52,drift(11,0,3,l(pale,r(27,()=> 'M'+(-401+n(221))+' '+n(28)+'h'+n(54)),2)));
  return sky('#053d70','#ed7950','#ffd37d',744)+moon(1486,394,168)+
    mist(277,pale,165,132,21)+skyline(655,217,'#2a3f56')+box('#2a3f56',0,654,1920,66)+landmark('sydney',1268,721,8.55)+l(ink,'M659 712H1920',22)+
    fade(.41,l(gold,r(29,i=>'M'+(745+i*33)+' 717v'+(n(60)+20)),5))+
    birds(1070,178,5)+water(720,'#288bbb',1506,321)+fade(.39,l('#ffd460',r(26,i=>'M'+(962+i*35)+' 724v'+n(36)),3))+
    boat(1743,861,.69)+boat(879,806,.38)+at(1221,876,drift(231,-4,33,sway(1.3,7,ferry+wake)))+
    wharf+lantern(820,816,1.66)+brush(0,1088,620,122,115,dark);
};
