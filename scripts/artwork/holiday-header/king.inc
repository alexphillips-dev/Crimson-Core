    case 'king': {
      // Look out from between the stone colonnades onto the reflecting pool.
      sky=gradientSky('#111632','#30275a','#8064ac','#f3a759');
      above=glow(63,41,95,69,.76,'haze')+fieldStars(53)+flock(235,36);
      far=fade(.62,city('low'))+fade(.7,ridge(74,72,15,12,ink))+
        p('M55 71L59 20 62 13 65 20 69 71Z',ink)+l('M56 69L60 20',gold,1.1)+
        plane(74,45,1,88,save('tree',grove(0,0,.52)));
      ground=water(70,ink,gold,62)+p('M-90 69H17L-184 100H-3000V84ZM90 69H76L245 100H3000V84Z',ink);
      const column=save('marble',p('M-12 94L-9 9H9L12 94Z',ink)+rect(-14,0,28,9,black)+rect(-17,91,34,6,black)+
        l('M-13 5H14M-11 9H11M-10 89L-9 10M-6 12V88M6 10V88M-13 92H13',b,.78));
      mid=r(8,i=>at((i%2?-1:1)*(130+72*(i>>1)),0,1,column))+
        at(-18,33,.79,act('bank',7,emblem))+
        at(-18,87,1,rect(-26,-15,52,21,black)+rect(-33,-18,66,5,black)+
          l('M-26-15H26M-24-19Q-21-35-13-30M20-19Q18-30 11-28',gold,1)+
          d(-13,-30,2,black)+d(11,-28,2,black));
      const sign=rect(-1,-21,2,27,black)+rect(-12,-33,24,15,black)+
        rect(-10,-31,20,11,b)+at(0,-25,.46,heart);
      close=r(10,i=>at((i%2?-1:1)*(100+i*36),84+i%5,1,rot(i%3*7-8,sign)))+
        spectators(9,black);
      break;
    }
