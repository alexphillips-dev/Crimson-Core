    case 'kingsday': {
      sky=gradientSky('#2a65a8','#fa9c61','#ffc774',ink);
      above=clouds(.23)+garland(-3,143,a);
      far=city('canal');
      ground=water(76,'#4f567f',gold,63);
      mid=land('canal',-74,79,.95)+land('canal',147,79,.78)+
        plane(84,109,1.06,225,save('boathouse',rect(-38,-31,76,31,ink)+windows(-30,-26,6,10,20,'#ffca6a')+
          p('M-43-31L-21-53 41-31Z','#dc591f')))+
        at(35,76,1,p('M-47 0V-29H47V0H28Q0-37-28 0Z',ink)+
          l('M-46-25H47M-32 0Q0-45 32 0',a,2)+boxes(17,-42,-36,5,1,8,black)+rect(-43,-36,82,1,black));
      const bike=d(-10,0,7,black)+d(10,0,7,black)+d(-10,0,5,a)+d(10,0,5,a)+l('M-10 0L-4-9 9-9 0 0-10 0M0 0L-6-12M10 0L8-13H14',ink,2);
      mid+=at(13,36,.61,bike);
      close=at(45,91,1,act('row',14,p('M-57-11H57L43 0H-40Z',ink)+
        l('M-45-8H48',a,3)+scene(emblem,0,-25,.47)+
        r(6,i=>at((i%2?1:-1)*(22+(i>>1)*9),-11,1,d(0,-12,3,ink)+rect(-3,-9,6,9,a))),6))+
        band('blooms',364,88,12,r(9,i=>at(9+42*i,93+i%2*4,.33,motif)));
      drift(d(0,0,2,a),'fall');
      break;
    }
