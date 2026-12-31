    case 'midsummer': {
      sky=gradientSky('#358384','#94dab5','#fff6a5','#ffbf55');
      above=sun(72,39,31)+flock(-219,21)+clouds();
      far=hills(52,'#325b5a')+
        plane(81,81,1.08,187,save('birch',rect(-2,-53,4,53,cream)+boxes(2,-2,-42,2,2,2,ink)+
          l('M-2-11H1M0-29H2M-2-25H1',black)+leaves(0,-52,.7,'#256a4c')+leaves(9,-39,.59,'#3a8845')));
      ground=meadow(74,'#49663f')+band('grasslight',411,62,30,l(r(38,i=>'M'+(8+i*10)+' 89q4-10 2-'+(10+i*13%17)),b,.9));
      const wreath=save('wreath',spin(9,at(0,-14,.56,motif)));
      const redbarn=save('farm',p('M-31 0V-28L-16-41H20L34-29V0Z','#aa272f')+
        p('M-35-26L-18-45H23L38-26Z',cream)+p('M5-26L20-42 35-26Z','#9d1f28')+
        rect(13,-22,15,22,ink)+l('M13-22L27 0M27-22L13 0M-31-25V0M-1-25V0',cream,2)+boxes(3,-26,-19,9,6,11,gold));
      mid=at(-145,79,.94,redbarn)+at(147,71,.55,cabin)+at(184,83,.74,redbarn)+
        bulbs(-140,27,.674,13,cream)+bulbs(33,27,.7,14,a)+l('M-140 27V38M145 27V57',ink,2)+
        l('M0 88V12M-42 27H42',ink,5)+act('twinkle',4,l('M-41 26H41M0 18V87',gold,1.5))+
        at(-34,27,1,act('sway',3,at(0,18,1,wreath)))+at(34,27,1,act('sway',4,at(0,18,1,wreath)))+
        scene(motif,0,15,1.22);
      const dancer=save('dancer',d(0,-23,4,ink)+p('M-10-5L-3-18H3L10-5Z','#df5d46')+
        l('M-13-20L-2-14 2-14 13-20M-5-5L-7 0M3-5L6 0',ink,2.4)+at(0,-27,.35,motif));
      close=r(2,i=>at(i?71:-71,85,1,act('sway',3+i,
        at(-25,0,1,dancer)+at(0,0,1,dancer)+at(25,0,1,dancer))))+
        r(2,i=>at(i?35:-35,28,1,act('streamer',7,l('M0 0q-17 22-7 41M0 0q10 15 1 39',b,2.5))))+
        at(0,6,1,act('twinkle',8,r(30,i=>d(-154+i*11,57+i*13%34,1.4,gold))));
      drift(motif,'float',.28);
      break;
    }
