    case 'epiphany': {
      sky=gradientSky('#090c2b','#422e64','#b76c5b','#ffaf50');
      above=fieldStars(67)+at(58,21,1,act('twinkle',6,glow(0,0,73,41)+
        at(0,0,.53,emblem)+p('M-2 0L0 36 2 0Z',cream)));
      far=fade(.57,city('domes'))+
        p('M-3000 62H-234Q-134 96 16 63Q79 36 109 59T338 61H3000V101H-3000Z','#6c3548')+
        p('M89 57V37H95Q105 19 116 37H124V46H142V29H147V21H149V29H153V50H171V80H87Z',ink)+
        boxes(4,98,43,6,2,3,a);
      ground=ridge(79,165,17,4,ink)+p('M-584 82Q-179 69-71 75T169 78Q213 74 498 80V100H-584Z',ink);
      const camel=save('camel',p('M-25-16Q-19-24-12-22Q-6-33 2-21L12-20 17-36 24-37 30-32 25-30 22-31 18-18 11-14-7-12-19-17-24-11Z',black)+
        p('M-16-24H4V-15H-16Z','#ac5844')+l('M-13-18H2',gold,1.3)+
        d(-6,-38,4,black)+p('M-15-23L-9-35H-4L2-23Z',black)+
        p('M-11-42L-10-46-6-43-2-46-1-42Z',gold));
      mid=at(0,80,1,act('row',45,r(3,i=>at(-90+i*54,1,.96,
        camel+at(-14,-15,1,act('stride',2.8,l('M0 0L-2 15M22 0L25 15',black,3),i))+
        at(-12,-15,1,act('stride',2.8,l('M0 0L-4 15M23 0L20 15',black,2.8),i+1.4)))),21));
      close=ridge(96,85,10,1,black)+fade(.5,act('row',23,l('M18 88Q149 82 238 89M-304 92L-123 86',a)));
      break;
    }
