    case 'thanksgiving': {
      sky=wall('#411a1e','#96513a',31,11);
      above=rect(-181,-2,362,84,gradient('glass',[[0,'#62416a'],[.49,'#db7952'],[1,'#ffbd5a']]))+
        sun(-73,44,27)+p('M-181 52L-137 45-56 69-9 48 19 54 73 36 130 71 181 53V83H-181Z',ink);
      far=scene(cabin,77,77,.83)+at(88,41,1,act('steam',5,fade(.54,d(0,0,6,cream)+d(-9,-3,4,cream)),2))+
        r(8,i=>at((i%2?-1:1)*(111+20*(i>>1)),79,.4+i%3*.34,grove(0,0)))+
        at(-74,44,1,act('toss',7,leaf,3))+boxes(7,-184,-1,60,6,83,ink)+rect(-182,25,364,4,ink);
      ground=floor(76,'#71362b')+floor(84,ink)+floor(97,'#99502e');
      const pie=p('M-38 0H38L30 12H-30Z','#9f5334')+ellipse(0,-1,38,7,gold)+ellipse(0,-3,32,6,'#b14a29')+
        l('M-23-1L-14-7M-15 1L-6-8M-5 2L5-8M6 1L15-7M17 1L24-6',gold,3);
      mid=scene(emblem,-75,69,.73)+scene(emblem,-106,76,.46)+at(0,75,1,pie)+
        r(3,i=>at(i*14-17,68,1,act('steam',4+i,l('M0 0Q-6-5 0-11T-2-22',cream,1.5),i*2)))+
        at(62,81,1.6,candle)+flame(62,46,.39)+at(81,83,1,candle)+flame(81,61,.27);
      close=plane(84,76,1.27,194,save('bottles',p('M-16 0V-24L-7-32V-49H5V-32L15-24V0Z',black)+
        l('M-12-19V-7M-7-43H6',b,2)+rect(-9,-53,17,7,'#894331')))+
        r(7,i=>at(i*42-126,91,.55,rot(i*48,leaf)));
      break;
    }
