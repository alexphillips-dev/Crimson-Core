    case 'diwali': {
      sky=gradientSky('#2b0c3a','#982255','#e45130',ink);
      above=fieldStars(46)+flare(-183,31,.6,2.8)+flare(192,37,.77,4.6);
      far=fade(.5,city('domes'))+land('palace',0,79,1.05);
      ground=water(79,'#902254',a)+p('M-82 100L-39 66H39L82 100Z',ink);
      const petal=p('M0 0Q-8-16 0-27Q9-16 0 0Z',b)+d(0,-21,2,gold)+p('M-1-12L0-18 2-10Z',a);
      const clay=save('diya',motif+glow(0,-3,22,20));
      mid=r(2,i=>at(0,77,1,act('twinkle',2.9,r(10,j=>at((i?1:-1)*(67+j*42),0,.79,clay)),i*1.5)))+
        r(2,i=>at(i?-116:116,82,.81,rect(-2,-30,4,30,black)+at(0,-41,.54,emblem)+
          flame(0,-40,.33)+rect(-9,-5,18,4,a)));
      close=at(0,87,'2.2 .47',spin(16,petal)+d(0,0,12,gold))+
        at(0,67,.63,emblem)+flame(0,69,.46)+glow(0,61,42,23,.66)+
        r(4,i=>at((i%2?1:-1)*(i<2?65:102),89,1,clay));
      drift(d(0,0,1.6,gold),'float');
      break;
    }
