    case 'canada': {
      sky=gradientSky('#312644','#ed4050','#ffd791',ink);
      above=sun(-104,48,31)+clouds(.25)+flock(206,25);
      far=mountain()+p('M-226 72L-150 36-109 52-56 20-28 39 14 7 57 39 72 28 158 73Z','#432034')+
        p('M-91 41L-56 20-30 37-52 31-55 39-60 30ZM-26 39L14 7 58 39 34 30 36 39 15 21 11 36 5 25Z','#ffb7a4')+
        woods(1.36);
      ground=water(70,'#763948',gold,-108,148);
      const boulder=p('M-84 0L-49-12-28-5 5-10 66 0Z',ink)+at(-39,-4,.8,pine)+at(-57,-7,.42,pine);
      mid=at(-182,85,1,boulder)+at(156,81,'-1 .79',boulder)+
        at(43,82,1,p('M-39 0Q-18-15 17-5L64 0Z',ink)+
          rect(-1,-52,2,47,black)+at(0,-51,1,act('flag',4,
            rect(0,0,48,24,cream)+boxes(2,0,0,36,12,24,'#da1f33')+at(24,13,.96,leaf))));
      close=at(-37,92,1,act('row',16,p('M-42-8Q-9 1 44-8L31 0H-29Z',black)+
        p('M-19-4V-13Q-11-24-3-10V-4Z',ink)+d(-11,-19,4,black)+
        at(-7,-12,1,act('paddle',3,p('M-1-6H1V9H3V15H-3V9H-1Z',gold)))+
        l('M-34-5Q0-1 35-5',a,1)));
      drift(leaf,'fall',.42);
      break;
    }
