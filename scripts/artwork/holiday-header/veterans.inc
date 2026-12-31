    case 'veterans': {
      sky=dusk('#4e527e','#b88359');
      above=glow(0,49,95,91)+fieldStars()+flock(-248,26);
      far=fade(.53,mountain())+plane(81,64,1,198,save('grove',grove(0,0,.64)));
      ground=water(79,ink,b);
      const column=save('column',p('M-10 0V-5H-7V-57H-10V-63H11V-57H8V-5H11V0Z',black)+
        l('M-7-58H8M-7-5V-51M-2-54V-6M3-55V-6',a,.8));
      mid=rect(-124,79,248,5,black)+rect(-108,74,216,6,black)+
        r(6,i=>at((i%2?-1:1)*(53+(i>>1)*21),77,1,column))+
        rect(-112,10,224,6,black)+rect(-108,13,216,1,gold)+
        at(0,46,1,ring(0,0,.84)+at(0,-30,1,act('sway',9,scene(emblem,0,30,.9))))+
        r(2,i=>at(i?-153:153,86,i?'-1 1':1,l('M0 1V-69',black,2)+d(0,-69,2,gold)+
          at(0,-67,1,act('flag',7,p('M0 0C21-9 26 8 48 0V24C23 32 24 14 0 24Z',i?b:a)+l('M0 11C21 2 26 19 48 11',cream,2),i*3))));
      close=boxes(11,-102,82,20,4,1,a);
      break;
    }
