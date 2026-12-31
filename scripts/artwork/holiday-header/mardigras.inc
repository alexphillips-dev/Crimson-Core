    case 'mardigras': {
      // Ironwork balconies, strings of beads and a brass band.
      sky=gradientSky('#10082d','#712d71','#8b5f53',ink);
      above=glow(-28,49,216,63,.94,'haze')+fieldStars(48);
      far=fade(.5,city('old'));
      const balcony=save('balcony',rect(-63,-81,124,81,ink)+
        windows(-57,-72,5,22,29,'#ad6946')+windows(-57,-33,5,22,29,'#cf8a4c')+
        rect(-67,-43,134,6,black)+rect(-68,-61,136,3,black)+
        boxes(15,-64,-60,9,1.5,17,black)+p(r(14,i=>'M'+(i*9-63)+' -50l4-6 4 6-4 5Z'),black)+
        bulbs(-63,-41,.79,18,b));
      ground=plane(84,129,1.36,157,balcony)+floor(84,black);
      mid=r(3,i=>at(0,-2,1,act('sway',8+i,r(50,j=>{
        const t=j/49;
        return d(Math.round(262*t-131),Math.round((147+i*32)*t*(1-t)),2.6,[a,gold,b][i]);
      }),i)))+
        at(0,58,.97,d(0,0,32,ink)+at(0,0,.86,act('twinkle',6,emblem)));
      const horn=save('horn',p('M0 0H21Q36 0 46-11V14Q34 4 21 4H0Z',gold)+
        ellipse(46,1,5,13,'#ad581c')+l('M8 0V12H27V4M12 3V-6M17 2V-6M22 2V-6',gold,3)+
        d(-5,0,8,ink)+p('M-14 34L-10 8 0 7 9 36Z',ink)+rect(-15,-9,19,4,b)+rect(-12,-18,13,10,ink));
      close=r(4,i=>at((i%2?1:-1)*(96+(i>>1)*61),65,i%2?'-1 1':1,act('sway',2+i*.14,horn,i)))+
        spectators(15,black);
      drift(motif,'fall',.25);
      break;
    }
