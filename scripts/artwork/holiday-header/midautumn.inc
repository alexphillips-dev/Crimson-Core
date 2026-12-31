    case 'midautumn': {
      sky=gradientSky('#221136','#7d3554','#eca96c',ink);
      above=glow(0,38,153,84)+fieldStars(47);
      far=mountain()+land('pagoda',-157,81,.79)+branches(leaf);
      ground=water(75,'#8d3e5a',gold);
      mid=at(-37,45,1.03,emblem)+sail(167,89,.62)+
        at(-15,17,1,act('row',24,fade(.45,p('M-164 9Q-93 3-78 6Q-56-8-43 6L10 10ZM9 28Q46 23 65 25Q82 13 103 25L164 29Z',cream))));
      const cake=save('mooncake',rect(-12,-7,24,7,'#bd582e')+boxes(6,-11,-7,4,2,7,'#91331f')+
        ellipse(0,-7,12,4,gold)+at(0,-7,'1 .34',spin(8,p('M0 0L-2-8 2-8Z','#b85a2f'))));
      const tea=p('M-17-12Q-23-27-6-32H8Q19-30 21-20L33-29 36-26 22-10Q19-2 11 0H-9Q-14 0-17-12','#5d2845')+
        l('M-16-24Q-39-31-15-10M-13-32H11',a,3)+d(0,-36,3,b)+at(2,-17,.66,flower);
      close=at(44,88,1,rect(-56,-4,110,6,ink)+boxes(2,-48,0,86,6,15,black)+at(-6,-4,1,tea)+
        at(-38,-5,1,cake)+at(-33,-13,.73,cake)+p('M22-16H45L41-4H28Z',gold)+
        at(33,-16,1,act('steam',5,l('M0 0Q-6-5 0-10T-3-18',cream,1.4),2)));
      drift(leaf,'fall',.2);
      break;
    }
