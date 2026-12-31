    case 'patrick': {
      sky=gradientSky('#1d6270','#acd9ac','#f7c478')+clouds(.64);
      above=at(-28,88,1,fade(.52,act('pulse',8,r(5,i=>'<path d="M-'+(110-4*i)+' 0a'+(110-4*i)+' '+(79-4*i)+' 0 0 1 '+(220-8*i)+' 0" stroke="'+['#ff878f',gold,a,'#7af2ea','#cab7ff'][i]+'" stroke-width="4" fill="none"/>'))));
      far=fade(.74,ridge(53,110,27,1,'#458578'))+
        p('M-3000 42H-244L-63 61Q-26 74 67 58T406 51H3000V100H-3000Z','#2e615a')+
        p('M-221 41H-178L-173 51-141 55-98 64H-216Z',ink);
      ground=water(63,'#2d9497','#c9ffe7',-153,64)+p('M-3000 59H-202Q-120 89-59 67T213 49H3000V100H-3000Z','#254c39')+
        fade(.45,l('M-399 69Q-121 101-55 79T259 66M-249 73L-165 90M132 58L67 93',b,1.2));
      const stone=p('M-20 0V-19L-10-27H16L24-17V0Z',cream)+p('M-26-17L-15-33H12L26-17Z',ink)+rect(-9,-13,8,13,'#18513a')+
        rect(8,-14,8,9,ink)+rect(-15,-37,5,11,ink);
      mid=at(-10,67,1.2,stone)+at(44,66,.82,stone)+at(119,56,.58,stone)+
        at(-24,21,1,act('steam',6,fade(.54,d(0,0,6,cream))))+
        p('M-188 42V16H-173V30H-145V20H-134V54Z',ink)+boxes(3,-188,12,6,4,6,ink);
      close=band('drystone',124,82,18,rect(0,87,124,13,ink)+
        boxes(10,0,83,12,11,5,'#557360')+boxes(9,4,89,13,12,4,'#475756')+boxes(11,0,94,11,10,5,'#253e36'))+
        at(99,92,1.04,act('sway',4,at(0,-15,1.17,clover)))+flock(-107,21,.78);
      break;
    }
