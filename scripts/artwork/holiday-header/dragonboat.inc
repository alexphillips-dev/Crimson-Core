    case 'dragonboat': {
      sky=gradientSky('#103660','#71b8bd','#ffd688','#164b5a');
      above=sun(125,41,29)+clouds()+flock(-131,23,.8);
      far=mountain()+land('pagoda',174,67,.71)+land('pagoda',-209,67,.83)+
        fade(.63,ridge(63,73,13,2,ink));
      ground=water(61,'#2f8b8c',b,115,132);
      const rower=save('team',d(-4,-14,5,black)+p('M-7 0L-10-11H-2L6 0Z',ink)+
        rect(-10,-17,12,3,a)+l('M-7-10L3-5',ink,3));
      const paddle=save('oar',rect(-1,-6,2,21,gold)+p('M-3 12L-1 22H2L3 12Z',gold));
      const bow=p('M-16 5L-8-17-18-34-4-27-6-42 8-29 26-23 23-15H8L15-11H27L23-6H8L4 12Z','#d84a25')+
        p('M-17-33L-29-45-19-43-21-51-8-32M6-31L11-38 12-27M15-15H20L18-11Z',gold)+
        d(5,-23,5,cream)+d(7,-23,2.6,black)+l('M24-20Q40-32 43-18M24-19Q32-22 38-9',b);
      mid=at(0,71,1,act('race',23,
        p('M-115-15L-82-2H78L92-11 78 13H-91Z','#a52e21')+l('M-101-5L-83 1H77',a,3)+
        at(84,0,1,bow)+r(9,i=>at(i*17-71,0,1,rower+at(3,-5,1,act('paddle',1.46,paddle,i*.037))))+
        act('ripples',2,l('M-134 12L-66 14M42 16H78M80 13L92 18M-103 12L-112 7',cream,1.6)),11));
      close=band('chop',173,76,24,p('M0 95Q21 92 33 89L30 92 63 91 48 93 101 91 52 100H0Z','#15525f')+
        p('M111 98Q123 98 129 95L143 94 140 95 173 95V100H111Z','#195965'));
      break;
    }
