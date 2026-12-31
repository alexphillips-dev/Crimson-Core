    case 'spring': {
      // Perspective path passing under flowering canopies.
      sky=gradientSky('#8a5481','#eca5bb','#fff5c3')+fieldStars(29);
      above=sun(-3,54,19)+clouds(.24);
      far=hills(54,'#9e6f8f');
      ground=meadow(61,'#42705d')+p('M-6 61H7L119 100H-102Z','#f5baae')+l('M-7 61L-95 100M6 61L113 100',gold,1.5);
      const cherry=save('flowering',p('M-6 0V-25L-44-57-9-35-19-73-5-51 0-35 14-62 8-37 45-58 8-26 4-12 7 0Z',ink)+
        leaves(-18,-51,1.2,'#a24680')+leaves(23,-46,1.2,'#a24680')+
        r(16,i=>at(-43+(i*31%87),-47-(i*13%29),.61+i%4*.24,motif)));
      mid=r(6,i=>at((i%2?-1:1)*[22,31,57,82,171,255][i],66+i*6,.44+i*.23,cherry))+
        band('branch',233,0,29,at(110,79,1.24,cherry)+at(42,74,1.2,cherry)+at(175,71,1.11,cherry));
      close=at(0,51,.8,act('bank',4,act('flap',1.6,p('M0 0Q-26-32-15-5Q-13 6 0 0Q24-32 17-5Q12 6 0 0Z',b))+l('M0-4V6',ink,1.5)))+
        at(-54,69,.28,act('toss',6,motif,2));
      drift(p('M-3-5Q6-3 4 3Q-3 4-3-5Z','#ffd6e7'),'fall',.71);
      break;
    }
