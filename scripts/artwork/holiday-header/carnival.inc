    case 'carnival': {
      sky=gradientSky('#51125b','#be3275','#762297',ink);
      above=fieldStars(32)+garland(-7,185);
      far=city('old');
      ground=floor(81,black);
      const feather=save('plume',p('M0 0Q-22-17 0-53Q18-17 0 0Z','#a332a6')+
        p('M0-22Q-12-36 0-48Q12-36 0-22Z',a)+d(0,-34,4,b)+l('M0 0V-29M-8-23L0-18 11-26M-6-14L0-9 7-17',gold,1.45));
      mid=r(2,i=>at(i?107:-107,82,1,act('sweep',3.6,fade(.42,p('M0 0L-29-93H29Z',i?b:a)),i*4)))+
        plane(84,136,1.47,186,save('drums',p('M-23-23H23L18 0H-19Z',b)+ellipse(0,-23,23,6,gold)+
          l('M-19-19L-9 0 1-18 11 0 19-19',ink,2)+l('M11-27L-23-50M-11-23L22-43',gold,3)))+
        at(0,71,1,act('row',14,r(11,i=>rot(i*17-85,at(0,-17,.94,feather)))+
          at(0,-19,1,act('bank',3,emblem))+
          p('M-84-1L-62 20H62L84-1Q0 21-84-1',ink)+boxes(17,-65,12,8,4,4,gold),7));
      close=spectators(14,black);
      drift(motif,'fall',.57);
      break;
    }
