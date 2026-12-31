    case 'newyear': {
      // A sunrise boardwalk with a marina and a revolving wheel.
      sky=gradientSky('#13486e','#ec8778','#ffd59e','#68a6af')+clouds(.3);
      above=sun(-76,65,33)+flock(-144,17,.82);
      far=fade(.66,ridge(73,124,18,3,'#4a3d65'))+
        fade(.56,ridge(83,51,21,1,ink));
      const yacht=save('yacht',p('M-36-10H31L20 0H-27ZM-19-21H12L19-11H-24Z',ink)+
        l('M-8-20V-56L17-19M-8-56L-32-11',ink,1.5)+p('M-8-55H8L-8-49Z',b)+
        boxes(4,-17,-18,7,4,4,gold)+l('M-26-6H21',a,1));
      far+=plane(80,89,.97,165,yacht);
      ground=water(79,'#6e6da1',gold,-71,67);
      const wheel=spin(12,l('M0 0L-10-36 10-36 0 0',ink,.95)+l('M0 0V-39',gold,.84)+
        d(0,-39,4,ink)+d(0,-39,2.8,b));
      mid=at(11,43,.95,p('M-19 43L0-4 19 43H13L0 7-13 43Z',black)+ring(0,0,1)+
        act('spin',35,wheel)+d(0,0,8,ink)+scene(star,0,0,.7))+l('M-47 83H71M-38 83V89M50 83V89',ink,3);
      close=sail(127,92,.78)+sail(-235,92,1.12)+sail(362,87,.56)+
        r(2,i=>at(i?-257:285,88,1,l('M-46 0H43M-38 0V9M37 0V9M-27-16H27',ink,3)+
          boxes(7,-28,-16,9,2,16,ink)+boxes(8,-33,-22,9,4,6,gold)))+
        r(2,i=>at(i?-487:379,96,i?.88:1.18,rect(-6,-32,12,32,cream)+rect(-6,-18,12,8,'#b33431')+
          rect(-11,-35,22,6,ink)+lamp(0,-41,1.2)+p('M-11-45L0-53 11-45Z',ink)+p('M-31 0L-12-7H12L31 0Z',ink)));
      break;
    }
