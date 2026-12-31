    case 'festive': {
      sky=gradientSky('#101b4c','#704699','#c9466a',ink);
      above=fieldStars(37)+flare(-98,35,.68,2.9)+flare(138,32,.62,4.6);
      far=city('domes');
      ground=floor(80,ink)+plane(82,116,1.14,141,save('fair',rect(-35,-21,70,21,'#b92b55')+
        boxes(7,-32,-20,10,5,18,gold)+p('M-42-21Q-15-26 0-45Q15-26 42-21Z',a)+
        l('M0-45V-59',black,1)+p('M0-59L18-56 0-51Z',b)));
      const horse=save('horse',rect(-1,-34,2,42,gold)+p('M-16-11Q-9-8-2-11L4-20 10-17 15-12 9-12 6-14 7-6 14-2 10 2 3-4-7-3-12 4-16 4-12-6-19-3Z',cream)+
        rect(-8,-11,8,4,b));
      mid=rect(-7,31,14,52,gold)+rect(-63,79,126,6,b)+
        r(4,i=>at(-41+i*28,68,1,act('lift',3,horse,i*.7)))+
        p('M-69 39Q-28 33 0 11Q28 33 69 39Z',b)+p('M-47 39L0 11 44 39H26L0 15-26 39Z',gold)+
        rect(-72,39,144,7,ink)+boxes(20,-69,41,7,4,3,gold)+
        at(0,16,.41,act('spin',24,emblem))+
        bulbs(-211,31,.87,13,b)+bulbs(72,31,.87,13,b);
      close=spectators(13,black);
      drift(star,'fall',.24);
      break;
    }
