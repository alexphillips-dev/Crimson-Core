    case 'saints': {
      // Gothic windows and tiers of votives catch the light.
      sky=wall('#150e27','#392238',26,10);
      const lancet=save('lancet',p('M-19 0V-44Q-18-56 0-71Q18-56 19-44V0Z',ink)+
        p('M-15-5V-43Q-14-54 0-64Q14-54 15-43V-5Z','#514ea4')+
        l('M-15-5V-43Q-14-54 0-64Q14-54 15-43V-5Z',gold,.86)+
        p('M0-9L-11-37 0-59 11-37Z','#bd4362')+d(0,-40,8,gold)+
        p('M-3-14L-7-28 0-38 7-28 3-14Z',b)+
        l('M-3-11V-41M3-11V-41M-10-32H10',ink,.81));
      far=plane(80,56,1.13,89,lancet);
      const rose=save('rose',spin(12,p('M0 1Q-13-18 0-36Q13-18 0 1Z','#7342ba')+
        p('M0-6L-4-23 0-34 4-23Z','#b95878')+d(0,-27,2,a)+l('M0-3V-23',b,1.2)))+
        d(0,0,9,gold)+spin(6,d(0,-6,2,ink));
      mid=at(0,41,1,d(0,0,39,black)+d(0,0,37,a)+d(0,0,36,ink)+rose+
        act('twinkle',9,glow(0,0,88,80,.57,'haze')))+
        fade(.36,act('wisp',12,p('M-22 29L-135 92H-83L-17 36ZM29 40L97 100H138Z',b)));
      ground=floor(74,black);
      const votive=save('votive',candle+glow(0,-22,23,27,.52,'lantern'));
      close=band('votives',149,51,49,r(7,i=>at(12+i*21,92,.38+(i*5%6)*.14,votive)))+
        rect(-3000,92,6000,4,'#954f3e')+r(3,i=>at(36*i-36,93,.68+i%2*.38,
          votive+flame(0,-22,.23)));
      break;
    }
