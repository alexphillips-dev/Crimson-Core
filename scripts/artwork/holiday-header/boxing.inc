    case 'boxing': {
      sky=gradientSky('#111d3d','#5c668c','#ff8069','#99cbdf');
      above=fieldStars(52)+clouds(.21);
      far=city('old');
      ground=floor(79,'#c5e2e5')+ridge(96,97,14,4,'#7392b1');
      const shop=save('shop',rect(-69,-80,138,80,'#663246')+rect(-72,-77,144,6,ink)+
        windows(-59,-65,4,29,61,'#f99d54')+
        p('M-74-55L-65-70H66L74-55Z',a)+boxes(10,-66,-70,14,6,15,cream)+
        rect(-72,-55,144,4,ink)+rect(-66,-6,132,6,ink)+
        at(-43,-7,.84,pine)+at(42,-7,.84,pine)+bulbs(-66,-53,.82,14,b));
      mid=at(0,81,1,shop)+plane(82,159,1.01,163,shop);
      const packageBox=save('gift',emblem);
      mid+=at(0,59,.68,packageBox)+at(-31,69,.32,packageBox)+at(30,64,.39,packageBox)+
        at(-101,91,.84,rect(-3,-59,6,59,ink)+p('M-13-76H13L7-54H-7Z',ink)+
          lamp(0,-65,1)+rect(-6,-69,12,9,cream)+p('M-15-74L0-86 15-74Z',cream));
      const sled=l('M-38-5H31Q40-6 43-12M-21-5V-12M20-5V-12',ink,2)+
        rect(-33,-16,62,5,'#bd453b')+at(-14,-31,.48,packageBox)+at(12,-27,.33,packageBox);
      close=at(0,97,1,act('glide',25,sled,15,'--from:-582px;--to:582px;'))+
        at(16,39,1,act('twinkle',4,glow(0,0,60,59,.5,'lantern')));
      drift(motif,'fall',.27);
      break;
    }
