    case 'joint': {
      // Father's Day and Juneteenth share the park on overlapping dates.
      sky=gradientSky('#174e86','#4799ba','#c8deba','#8fc975');
      above=clouds(.46)+flock(157,33,.62);
      far=fade(.43,city())+fade(.65,ridge(78,94,13,8,'#285852'));
      ground=floor(76,'#419451')+fade(.89,ridge(92,103,11,2,'#205044'))+
        p('M-281 100Q-148 62 78 83Q183 91 293 75L229 92Q158 98 69 88Q-98 71-183 100Z','#bfa765');
      const tree=save('park',grove(0,0,1.03)+leaves(-11,-42,.82,'#136144')+
        leaves(11,-51,.91,'#167245')+leaves(-8,-57,.8,'#409447'));
      mid=plane(84,79,1.16,138,tree)+at(-103,85,1.1,tree)+
        at(-73,84,1,rect(-30,-18,57,5,'#8b412e')+l('M-10-16L-27 0M5-16L22 0',ink,4)+
          l('M-35-8H32',ink,3)+p('M-17-18L-21-32H2L-2-18Z',a)+l('M-17-32Q-8-48-2-32',ink,2)+
          d(15,-24,6,'#dd4937')+d(9,-22,4,gold));
      const person=save('person',d(0,-33,5,black)+p('M-7-1L-3-29Q0-33 4-29L6-14 10 0H6L0-13-4-1Z',black)+
        p('M-3-27Q1-30 3-27L6-13H-6Z','#bb283d'));
      mid+=at(-8,85,1.4,person)+at(21,85,.85,person)+l('M-3 51L8 68 19 64M24 65L36 57',black,3)+
        at(35,57,1,act('sway',7,l('M0 0Q18 5 43-27',cream,1)+at(43,-27,1,rot(19,
          p('M-24-4L0-23 24-4 0 25Z','#1850a2')+p('M-24-4Q0-9 24-4L0 25Z','#cb1a35')+at(0,-2,.56,parts.blaze)))));
      close=band('lawn',167,88,12,p(r(19,i=>'M'+(i*8+7)+' 100l-4-'+(3+i*5%9)+' 4 3 2-7 1 9Z'),ink))+
        at(-104,11,1,bulbs(0,0,.46,11,cream))+l('M-30 11V77',ink,2)+
        r(3,i=>at((i-1)*94,96,.3,flower));
      break;
    }
