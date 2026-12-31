    case 'memorial': {
      sky=gradientSky('#261b39','#994757','#f6976e',ink);
      above=glow(0,29,178,64)+clouds(.18);
      far=fade(.51,ridge(65,81,24,7,ink))+plane(73,45,1.1,126,save('cypress',ellipse(0,-24,6,27,ink)));
      ground=floor(71,ink)+fade(.55,band('stones',47,43,57,r(3,i=>
        at(7+13*i,78+i*8,.47+.32*i,p('M-6 1V-15Q0-22 6-15V1Z',i?b:cream)+l('M-2-10H3M-1-8H1',ink,.8)))));
      mid=ellipse(0,80,109,14,ink)+ellipse(0,85,73,7,black)+
        p('M-41 86V78H-24V70H-17V59H17V70H24V78H41V86Z',black)+
        l('M-41 78H41M-24 70H24M-18 60H18',b,1)+flame(0,59,.83);
      close=at(0,98,1,act('twinkle',5,r(7,i=>at(55*i-165,0,.35+i%3*.15,candle))))+
        r(10,i=>at((i%2?-1:1)*(51+i*6),91+i%3,.48+i%3*.19,poppy));
      drift(d(0,0,1.5,gold),'float');
      break;
    }
