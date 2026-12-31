    case 'seollal': {
      sky=gradientSky('#3e385c','#f57a60','#ffe4b7','#ffce99');
      above=sun(-61,42,29)+clouds(.5);
      far=mountain()+plane(89,82,1.13,168,save('cedar',pine+l('M-14-17L-5-30M0-48L9-29',cream,2)));
      ground=floor(78,'#b0bdd3')+ridge(91,96,8,3,cream);
      const eaves=save('tiles',p('M-76-17Q-49-12-39-27H39Q55-12 76-17L63-7H-63Z','#1c2942')+
        l('M-78-19Q-55-12-39-27H39Q55-12 78-19',cream,2.2)+
        rect(-58,-9,116,6,'#15705f')+boxes(19,-55,-8,6,3,2,a)+l('M-63-10H63',gold,1.2));
      mid=rect(-62,50,124,33,'#842a33')+rect(-56,51,112,31,'#c64435')+
        windows(-46,51,9,10,30,ink)+at(0,54,1.16,eaves)+
        rect(-42,30,84,8,'#9b262a')+at(0,35,.83,eaves)+
        rect(-21,50,42,31,'#741725')+at(0,65,.35,emblem)+
        rect(-68,81,136,4,ink)+rect(-48,85,96,3,cream)+rect(-56,88,112,2,ink)+
        r(2,i=>at(i?-103:103,77,.63,eaves+boxes(3,-47,-6,46,4,23,ink)));
      const shield=rect(-10,-14,20,28,cream)+rect(-10,-14,20,5,a)+
        p('M-10 14L0-9 10 14Z',b)+d(0,0,4,ink);
      close=at(173,90,1,act('sway',6,l('M0 0Q-32-27-54-64',cream,1.2)+at(-54,-64,.87,rot(-33,shield))));
      drift(motif,'fall',.18);
      break;
    }
