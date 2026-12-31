    case 'peaceday': {
      sky=gradientSky('#16415e','#439fba','#adf4eb','#ffde90');
      above=clouds(.36)+glow(40,49,144,76,.74,'haze');
      far=fade(.6,ridge(69,161,29,2,'#286473'))+ridge(81,107,16,6,'#195955');
      ground=meadow(88,'#216558');
      const branch=save('olive',l('M0 0Q-14-24-76-42',ink,1.7)+r(7,i=>at(-9-i*10,-12-i*4,1,
        rot(i*4-66,p('M0 0Q-9-11 0-24Q10-9 0 0Z',i%2?ink:'#1b664d'))+
        rot(i*4-35,p('M0 0Q-6-12 0-21Q5-8 0 0Z',i%2?'#2a7850':b))+d(-4,0,2.5,ink))));
      mid=at(0,34,.78,act('bank',7,emblem+
        at(37,-3,.21,rot(125,branch))))+
        r(5,i=>at((i%2?-1:1)*(122+i*64),24+(i*11%22),.32+i%3*.12,act('row',17,emblem,i*4)))+
        at(18,94,.92,branch)+at(-13,94,'-.92 .92',branch)+
        plane(97,116,.87,188,branch);
      close=at(0,87,1,act('bloom',6,flower));
      drift(motif,'fall',.22);
      break;
    }
