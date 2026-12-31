    case 'family': {
      // Game night with cocoa, a patchwork throw and a sleeping cat.
      sky=wall('#642736','#ad5545',35,13);
      above=rect(-91,3,182,49,ink)+windows(-87,6,5,34,45,'#315b80')+sun(-44,16,10,true)+
        at(-15,48,.73,pine)+at(18,48,.53,pine)+at(64,48,.85,pine)+
        fade(.57,act('twinkle',8,p(r(21,i=>'M'+(i*8-81)+' '+(7+i*13%33)+'h1v1h-1Z'),cream)));
      far=plane(92,166,1.09,212,save('bookcase',at(-64,-82,1,books(0,0,22)+books(0,25,22)+books(0,51,26))));
      ground=floor(82,'#392537')+ellipse(0,92,132,9,'#a35248');
      const sofa=p('M-77 0V-37Q-77-46-65-46H65Q77-46 77-37V0Z','#18585a')+
        rect(-83,-21,166,22,'#246c67')+boxes(2,-87,-25,158,16,28,'#478371')+
        at(-47,-25,1,rot(-15,rect(-13,-12,26,19,a)+at(0,-2,.51,emblem)))+
        rect(27,-44,35,33,b)+p(r(5,i=>'M'+(28+i*7)+' -44h6v7h-6Zm0 14h6v7h-6Z'),'#cc5747');
      mid=at(0,83,1,sofa)+r(2,i=>at(i?-129:129,91,1,rect(-2,-62,4,62,ink)+rect(-13,-3,26,4,ink)+
        glow(0,-57,55,51,.81,'lantern')+p('M-23-49L-14-74H14L23-49Z',gold)))+
        at(19,59,1,act('breathe',6,ellipse(0,1,16,7,'#bb6746')+
          p('M-8 3L-18-8-14-5-7-10-5 3Z','#df8564')+l('M-14 0H-11',ink)));
      const mug=rect(0,-12,11,12,b)+l('M9-10Q23-9 10-3',b,2)+ellipse(5,-12,5,1.5,'#663623');
      close=at(0,87,1,rect(-58,-7,116,7,'#7a3929')+boxes(2,-54,0,100,8,11,ink)+
        rect(-29,-13,58,7,gold)+boxes(10,-29,-13,6,3,6,ink)+
        r(5,i=>at(i*12-21,-13,1,d(0,-8,3,i%2?a:b)+rect(-3,-6,6,6,black)))+
        r(2,i=>at(i?39:-49,-6,1,mug+act('steam',5,l('M6-13Q2-18 6-21T5-28',cream),i*2))));
      break;
    }
