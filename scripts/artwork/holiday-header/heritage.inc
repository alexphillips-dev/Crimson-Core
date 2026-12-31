    case 'heritage': {
      sky=wall('#184a4e','#986653',35,9);
      above=glow(0,52,147,88,.7,'haze');
      const arch=save('niche',p('M-42 0V-34C-43-94 42-94 42-34V0Z',ink)+
        l('M-38 0V-36C-38-88 38-88 38-36V-2',b)+
        glow(0,-28,32,51,.8)+p('M-15 0V-12H15V0Z',black)+
        p('M-12-13Q-25-35-11-43Q-5-46-11-54H11Q5-46 11-43Q25-35 12-13Z','#c9683e')+
        l('M-16-31H16M-17-26H17M-13-18H13M-9-50H9',gold,1.8)+
        l('M-6-40L-1-34 4-40 9-34',ink,2));
      far=plane(85,97,1.1,106,arch);
      ground=floor(83,ink)+rect(-3000,91,6000,2,black);
      mid=rect(-58,2,116,87,black)+rect(-50,9,100,72,ink)+rect(-45,14,90,61,'#105055')+
        scene(emblem,0,45,.9)+l('M-139 87H139M-77 81H77',gold,2)+
        r(2,i=>at(i?72:-72,87,.78,p('M-4 0V-36H4V0Z',black)+flame(0,-35,.58)));
      close=at(0,5,1,act('sweep',12,fade(.18,p('M0 0L-38 83H38Z',gold))))+
        at(0,91,'1 -.28',fade(.22,scene(emblem)));
      break;
    }
