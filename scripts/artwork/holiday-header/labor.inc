    case 'labor': {
      sky=gradientSky('#171d37','#b35337','#f1ae4e',ink);
      above=sun(-82,43,33)+clouds(.2);
      far=fade(.57,city('low'))+
        plane(78,107,1,151,save('truss',l('M0 0L3-54 8 0M-40-44H52M-26-44L5-57 44-44M26-44V-22',ink,3)));
      ground=water(78,ink,gold);
      // Both gears have the same tooth pitch and move one tooth per second.
      const gear=(n,radius)=>spin(n,p('M-2-'+(radius+2)+'h4v5h-4Z',black))+
        d(0,0,radius-2,black)+d(0,0,radius*.63,a)+d(0,0,radius*.4,ink);
      mid=land('mill',-58,81,1)+p('M48 82L67 48 109 48 130 82Z',ink)+at(67,51,1,ring(0,0,.8)+act('spin',16,gear(16,25.6)))+
        at(108.6,51,1,act('spin',10,rot(18,gear(10,16)),0,'animation-direction:reverse'));

      const lift=save('cargo',rect(-23,0,46,15,'#af4132')+boxes(10,-21,2,4,2,12,ink)+
        l('M-21 0L0-11 21 0M0-11V-45',black,1.8));
      mid+=at(-106,67,1,l('M0-46V-24',black,1.8)+act('lift',8,lift))+
        at(-170,81,1,l('M-8 0L1-76 9 0M-24-60H91M-22-59L0-75 85-60M-6-3L6-24-4-38 5-54',black,3));
      close=rect(-239,80,388,9,black)+boxes(13,-222,89,30,8,12,black)+
        at(-38,75,1,act('blink',4,glow(0,0,37,21)+spin(8,slash)));
      drift(d(0,0,2,gold),'float',.4);
      break;
    }
