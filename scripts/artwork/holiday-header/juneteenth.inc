    case 'juneteenth': {
      sky=gradientSky('#0d173c','#234584','#c34f5d',ink);
      above=glow(0,50,330,70)+fieldStars(40);
      far=fade(.6,city())+plane(85,93,1.2,156,save('trees',grove(0,0)));
      ground=meadow(75,ink);
      const pole=rect(-1,0,3,58,black)+d(0,0,2,cream);
      mid=p('M-98 74H98L127 91H-127ZM-104 11L-29 4H29L104 11Z',black)+
        boxes(7,-90,11,30,3,66,black)+rect(-100,12,200,65,ink)+
        p('M-100 57Q0 17 100 57V77H-100Z','#bf1d3f')+
        at(0,45,1,ring(0,0,.73)+act('beat',4,emblem))+
        r(2,i=>at(i?70:-70,22,1,pole+at(0,0,i?1:'-1 1',act('flag',4,
          rect(0,0,46,25,'#2551a9')+p('M0 14Q22 8 46 14V26H0Z','#d61e45')+at(23,13,.33,parts.blaze),i))))+
        r(6,i=>at((i%2?1:-1)*(136+(i>>1)*160),10,i%2?1:'-1 1',bulbs(0,0,1,12,cream)));
      close=spectators(10,black);
      drift(star,'fall',.19);
      break;
    }
