    case 'lights': {
      sky=dusk('#174568','#6c6fc6');
      above=auroraGlow(117)+fieldStars(83)+act('meteor',12,l('M314 6l66-12',cream,1.5),11);
      far=mountain()+woods(.82);
      ground=ridge(87,141,21,15,black);
      const tube=p('M-21-5H9V-10H41V10H9V5H-21Z',ink)+
        rect(36,-11,7,22,cream)+ellipse(43,0,4,11,b)+l('M-15-4H21M19-9H33',a,1.4);
      mid=p('M-53 81V53A31 31 0 0 1 9 53V81Z',ink)+rect(-57,52,72,5,black)+
        l('M-52 48Q-51 25-24 22Q-9 32-11 52',b,1.8)+
        windows(-44,64,4,11,10,a)+rect(-70,76,94,7,black)+
        at(-23,44,1,rot(-38,tube))+d(-24,44,8,black)+d(-24,44,4,a)+
        at(66,27,.73,act('spin',58,emblem))+
        r(2,i=>at(i?-116:142,35,1,act('twinkle',6,slash+glow(0,0,37,23),i*3)));
      close=at(-125,83,.64,l('M-20 0L0-51 20 0M0-51V0',ink,5)+at(0,-51,1,rot(-19,tube)))+
        act('twinkle',8,l('M66 27L99 34 142 35 174 10 200 21',b,.88)+
          d(99,34,2,b)+d(174,10,2,b)+d(200,21,2,b));
      drift(motif,'float',.22);
      break;
    }
