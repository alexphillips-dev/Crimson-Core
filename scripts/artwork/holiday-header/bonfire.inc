    case 'bonfire': {
      sky=dusk('#4f2250','#ff7743');
      above=fieldStars(46)+flare(-156,36,.72,2.1)+flare(192,33,.62,4.2);
      far=mountain()+woods(1.4);
      ground=meadow(83,ink)+ellipse(0,87,86,9,'#50212d')+glow(0,76,101,51,1)+
        r(17,i=>at(Math.floor(56*Math.cos(i*.37)),Math.floor(87+8*Math.sin(i*.37)),1,
          ellipse(0,0,7,3,ink)+l('M-4-2H4',a,.77)));
      const log=save('log',rect(-40,-4,80,8,'#421834')+l('M-39-3H37',a,1.4)+
        d(-40,0,4,'#d67443')+d(40,0,4,'#d67443')+d(40,0,2,ink)+d(-40,0,2,ink));
      mid=at(0,82,1,rot(7,log)+rot(-7,log))+flame(0,79,1.16)+flame(-15,80,.65)+flame(13,79,.82)+
        at(4,24,1,act('steam',4,fade(.4,d(0,0,10,ink)+d(-8,-4,9,ink))))+
        at(47,59,1,act('swirl',5,fade(.6,spin(6,at(0,-17,.32,slash)))));
      close=r(2,i=>at(i?117:-116,98,i?1:'-1 1',
        p('M-15 4L-7-31H12L19 4Z',black)+d(1,-36,11,black)+l('M-3-36L-37-15',black,6)+
        l('M-35-16L-42-46',a,1.5)+at(-43,-47,1,act('twinkle',2,spin(8,p('M0 0L-2-18 1-5Z',gold))))));
      drift(p('M-1 0L1-7 1 0Z',gold),'float',.58);
      break;
    }
