    case 'onam': {
      // Coconut backwaters and a woven houseboat behind a flower carpet.
      sky=gradientSky('#125958','#ffb343','#ffe680','#4d742b');
      above=sun(58,42,31)+clouds(.41)+flock(-113,27,.73);
      far=hills(55,'#4c7760');
      const palm=save('coconut',p('M-2 1Q-6-23 14-50Q2-23 4 1Z',ink)+
        at(14,-50,1,r(8,i=>rot(-110+i*28,p('M0 0Q11-22 30-8L18-10 20-7 12-10 13-7 8-7Z',ink))))+
        d(9,-46,3,a)+d(16,-46,2,b));
      far+=plane(70,53,1.0,134,palm);
      ground=water(69,'#17615b',gold,56)+at(95,76,.92,palm)+at(-202,80,'-.91 .91',palm);
      const houseboat=p('M-92-23Q-69-8 61-12Q90-17 96-29Q86-8 61 0H-57Q-78-4-92-23Z',ink)+
        p('M-62-12Q-59-46-21-46H11Q48-46 54-12Z','#c77833')+
        l('M-63-14Q-57-46-20-46H10Q46-46 53-14M-66-11H66',gold,2)+
        windows(-41,-33,5,16,21,ink)+boxes(10,-39,-32,8,2,16,b)+
        at(-2,-25,.36,emblem)+d(65,-36,4,black)+rect(62,-31,6,18,black)+
        l('M65-33L79-31M74-46L93 2',black,2);
      mid=at(-24,78,.93,act('row',24,houseboat,11));
      const petals=save('carpet',d(0,0,33,'#fc6941')+spin(12,p('M0 0L-6-29 0-32 6-29Z',gold))+
        at(0,0,.81,emblem));
      const flowerHead=save('flowerhead',motif);
      close=at(0,97,'2.1 .32',petals)+r(10,i=>at((i%2?1:-1)*(86+(i>>1)*46),94+i%3*2,1,
        at(0,0,.84,flowerHead)+at(14,3,.73,flowerHead)));
      drift(motif,'fall',.21);
      break;
    }
