    case 'harvest': {
      sky=gradientSky('#6c263e','#dd6f39','#ffcf6c',ink);
      above=sun(-26,52,36)+clouds();
      far=hills(53,'#742b2a')+plane(76,173,1.11,175,save('hay',cabin));
      ground=floor(74,'#b3652f')+band('crops',341,73,27,p(r(20,i=>
        'M'+(170+(i-10)*6)+' 76l'+((i-10)*9)+' 24h7Z'),ink)+rect(0,77,341,1,gold));
      const blades=spin(4,p('M-1 0V-36H5V-8Z',ink)+l('M-1-35H5M-1-25H5M-1-15H5',gold,.8));
      mid=at(21,38,1,p('M-16 46L-9 0 0-8 9 0 16 46Z',ink)+p('M-3 38V27H3V38Z',gold)+
        act('spin',21,blades)+d(0,0,3,a));
      const wheel=save('wheel',d(0,0,8,black)+spin(6,rect(0,1,1,5,a))+d(0,0,2.8,b));
      const tractor=p('M-17-6V-23H-3V-15H15L18-5Z','#8e322d')+
        rect(-16,-22,11,7,gold)+rect(-20,-25,20,3,black)+rect(12,-24,2,10,black)+lamp(16,-11,.3)+
        at(-12,-6,1.15,act('spin',1.4,wheel))+at(11,-3,.72,act('spin',.9,wheel));
      mid+=at(0,87,1,act('glide',19,tractor,13,'--from:-420px;--to:420px;'));
      close=at(-61,95,.82,act('sway',4,scene(emblem,0,-32,1)))+flock(174,22)+
        plane(100,79,.65,218,save('barley',at(0,-28,1,emblem)));
      drift(leaf,'fall',.22);
      break;
    }
