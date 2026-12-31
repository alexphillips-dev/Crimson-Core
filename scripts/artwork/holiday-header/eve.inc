    case 'eve': {
      sky=dusk('#3c72a2','#bce0ed')+fieldStars(49)+clouds(.11);
      ground=floor(79,'#688fc4')+p('M-3000 94Q-390 73-25 90T3000 98V104H-3000Z','#d9eeff'); above=sun(-23,38,31,true); far=fade(.52,ridge(67,71,24,6,ink))+woods(1.2);
      const deer=save('deer',p('M-9 0L4-2 8-9H14L9-5 7 2 5 4 11 10 5 9 0 4-7 4-15 8-12 4-7 2Z',black)+
        l('M10-7L6-14M8-10L3-11M-4 2L-9 10',black,1.3));
      const sleigh=p('M-68-8Q-57-5-42-6L-39-10Q-38-3-47 1H-63ZM-59-7L-54-19-48-6Z',black)+d(-52,-13,4,black)+
        l('M-68 3H-41L-36 0M-43-5Q-30 10 10-6L43-12',black,1.4)+at(-15,-3,.8,deer)+at(10,-6,.8,deer)+at(38,-12,.8,deer)+d(49,-19,1.5,'#ff4234');
      mid=at(0,45,1,act('glide',29,act('bank',4,sleigh,2),14,'--from:-530px;--to:525px;--up:12px;--down:-15px'));
      const house=save('house',cabin+lamp(0,-12,.9)+l('M-16-13h9M-12-17v9M7-13h9M11-17v9',ink,1));
      const town=band('hamlet',346,0,91,r(8,i=>at(i*43+21,86,.58+(i*5%7)*.026,house)));
      close=town+at(0,87,1.13,house)+at(13,45,.69,act('steam',4,d(0,0,6,cream)+d(5,-3,4,cream)))+
        at(123,91,1.05,house)+at(-110,93,.97,house)+l('M-175 96H-59M68 94H135M-13 90H16',a,2)+act('twinkle',4,scene(star,79,15,.82));
      drift(d(0,0,1.9,cream),'fall',.53);
      break;
    }
