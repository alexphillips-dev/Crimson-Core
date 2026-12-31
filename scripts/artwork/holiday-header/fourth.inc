    case 'fourth': {
      sky=dusk('#42336b','#9d2848');
      above=fieldStars(58)+flare(143,42,.87,2.38)+flare(-184,42,.7,4.8)+flare(395,37,.72,3.3)+flare(-423,53,.62,.4);
      far=fade(.65,city('low'))+land('cityhall',-163,80,.71);
      ground=water(79,ink,b,143)+at(-169,82,1,glow(0,0,101,18,.65));
      const mast=save('rig',l('M0 0V-62M-19-48H19M-23-28H23',black,2)+
        p('M-16-47H17Q11-36 18-30H-18Q-22-42-16-47ZM-20-27H21Q16-18 21-9H-23Q-27-22-20-27Z',cream)+
        p('M0-62l22 4-22 4Z','#e63452')+l('M-12-46Q-16-39-13-31M-16-26Q-21-18-17-11',gold,1.9));
      mid=at(0,86,1,act('bob',7,p('M-85-19L-21-12 86-17 66 1H-69Z',black)+
        at(0,-10,1.1,mast)+at(-47,-12,.73,mast)+at(44,-12,.83,mast)+
        l('M-47-52L0-78 44-61 91-19M0-78L-93-19M-78-13L-44-8 71-12',gold)+
        boxes(14,-68,-7,9,3,3,a)+at(0,-30,.62,ring(0,0,.58)+d(0,0,18,ink)+act('twinkle',4,star))));
      close=fade(.94,spectators(17,black));
      break;
    }
