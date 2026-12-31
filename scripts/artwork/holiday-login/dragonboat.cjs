'use strict';

module.exports = ({brush,a,b,ink,dark,paper,gold,n,fade,p,l,d,r,box,drift,sway,stamp,sky,moon,ridge,hills,
  water,banner,pagoda,at}) => {
  const head = p('#e64d36','M257-5L366-98 321-231 375-202 404-249 433-188 518-171 566-108 446-126 534-66 425-81 339 6Z')+
    p(gold,'M340-152L295-193 339-193 314-280 379-212 417-286 424-187Z')+
    d(gold,417,-155,26)+d(ink,422,-159,13)+d(ink,520,-146,6)+
    l(gold,'M482-119L549-58M418-79Q521 14 591-56',6);
  const rower=stamp('paddler',p('#bf3024','M-21-49V-110H18L44-52Z')+
    d('#b76949',2,-122,19)+l(a,'M-18-131H24',6)+l(gold,'M-21-95L28-83 51-109',13));
  const crew=r(9,i=>at(-342+i*73,0,rower(0,0)+at(32,-85,sway(23,2.3,
    l(paper,'M0-47V122',7)+box('#ffba43',-11,81,22,66)))));
  const wash=drift(15,0,2.3,l(paper,r(35,()=> 'M'+(n(702)-388)+' '+n(46)+'l15 -'+n(8)),3));
  const tail=p(gold,'M-431-98Q-512-266-610-258L-542-206-623-212Q-583-166-505-122L-551-166Z');
  const scales=r(19,i=>p(gold,'M'+(-368+i*34)+' -31q17 16 31 0q-11 28-31 0Z'));
  return sky('#0b514f','#60c8b2','#eef5c8',706)+moon(1083,296,157)+ridge(644,159,'#407872',294)+
    hills(633,'#185764',127)+pagoda(804,630,.85)+water(629,'#48a29f',1058,403)+banner(414,24,1680,204,29)+
    at(1175,801,drift(69,6,11,p('#c43424','M-538-151Q-425-32 354-76L309 0H-380Z')+
      l(gold,'M-527-133Q-405-34 315-59M-394-18H319',7)+tail+scales+head+crew+wash+
      fade(.68,l(paper,'M-536 11H371M-411 26H397M-404 43H302',3))))+
    drift(-140,1,9,l(b,r(37,()=> 'M'+n(1920)+' '+(920+n(170))+'h'+n(165)),4))+
    brush(423,1083,415,191,51,dark)+brush(1724,1083,245,211,38,dark);
};
