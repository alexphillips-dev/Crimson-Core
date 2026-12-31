    case 'goldenweek': {
      // Morning express beneath Mount Fuji and koinobori in the wind.
      sky=gradientSky('#1e5c84','#79d7dd','#ffcab0','#edd0ac');
      above=sun(47,33,27)+clouds(.51);
      far=fade(.73,ridge(71,106,13,4,'#136479'))+
        p('M-221 74Q-106 59-42 15H-18Q35 58 131 74Z','#205480')+
        p('M-122 54Q-83 45-42 15H-18L38 49-3 35 8 45-24 31-29 41-31 26-60 47-49 34-80 48-69 38Z',cream)+
        p('M-42 15H-18L-9 23-31 20-62 31Z',a)+
        fade(.76,ridge(74,58,11,6,ink));
      ground=floor(80,'#326056')+band('railspan',97,78,22,p('M0 78H97V86H92L76 92V100H66V92H31V100H22V92L8 86H0Z',ink));
      const coach=save('coach',rect(-59,-16,58,15,cream)+rect(-59,-6,58,3,'#2468aa')+
        boxes(8,-54,-13,6,4,5,ink)+rect(-61,-13,2,11,black));
      const express=r(8,i=>at(-60*i,0,1,coach))+p('M0-16H29Q40-16 64-3L60-1H0Z',cream)+
        p('M32-14L44-13 53-7H32ZM0-6H36L44-3H0Z','#1c5697')+boxes(4,2,-13,7,5,5,ink);
      mid=at(0,78,1,act('railway',18,express,8.8));
      const carp=save('carp',emblem+l('M-8-12Q0-6-8 0Q0 6-8 12M2-8Q10 0 2 8',gold,1.5));
      close=r(2,i=>at(i?101:-157,96,1,rect(-1,-82,3,82,ink)+d(0,-85,4,gold)+
        at(0,-72,1,act('flag',4.3,at(40,0,.9,carp),i))+
        at(0,-49,1,act('flag',3.8,at(28,0,.61,carp),i+.83))))+
        band('verge',179,88,12,r(10,i=>at(12+i*17,96+i%3,.51,flower)));
      drift(motif,'fall',.16);
      break;
    }
