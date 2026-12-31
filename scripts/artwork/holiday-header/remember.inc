    case 'remember': {
      sky=gradientSky('#25182a','#a74658','#cc8662',ink);
      above=glow(25,53,300,64)+clouds();
      far=hills(46,'#442642')+fade(.65,branches(poppy));
      ground=meadow(73,ink);
      const bloom=save('bloom',l('M0 0Q10-13 1-22','#517635',2)+p('M2-6L-6-12-6-7ZM5-15L13-21 10-15Z','#678338')+at(0,-24,.72,poppy));
      ground+=band('field',389,42,58,r(39,i=>at(8+i*9,70+(i*19%29),.21+i%6*.1,bloom)));
      mid=ellipse(0,88,74,9,black)+rect(-44,80,88,7,black)+
        at(0,82,1,scene(candle,0,0,1.95)+flame(0,-43,.47)+
          r(2,i=>at(i?30:-30,0,1,candle+flame(0,-22,.3))));
      close=at(-54,98,1.7,act('sway',6,bloom))+at(44,95,1.2,act('sway',8,bloom));
      drift(poppy,'fall',.23);
      break;
    }
