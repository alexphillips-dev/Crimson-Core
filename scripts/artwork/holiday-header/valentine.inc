    case 'valentine': {
      // Rose café at the edge of a canal. The brass sign sets the pace.
      sky=gradientSky('#3e1237','#e26a8d','#ffbd91','#ffe3ae');
      above=clouds()+flock(210,18,.67);
      far=city('old')+at(-178,0,1,bridge(0,119));
      ground=water(80,'#843653','#ffbe9b',-42,64);
      const cafe=rect(0,-54,118,54,'#43203a')+rect(8,-30,101,27,gold)+
        boxes(7,7,-33,16,3,33,ink)+l('M0-24H108M49-3V-28',ink,2)+
        p('M0-49H118L123-32H-6Z','#c83150')+boxes(8,0,-48,16,7,16,'#ffe1c0')+
        l('M-8-33H124M-2-54H119',ink,3)+at(-21,-39,.66,act('sway',5,ring(0,0,.65)+at(0,0,1.4,heart)))+
        l('M-21-57V-67H10V-50',ink,2)+rect(-27,-1,150,4,ink);
      mid=at(23,76,1,cafe)+at(142,76,.74,grove(18,0,1.35))+at(-180,79,1.25,grove(-98,0,1))+
        at(32,10,1,bulbs(0,-8,1.2,15,cream));
      close=at(-51,91,1,act('row',17,act('bob',5,p('M-49-13Q-8-1 40-12L51-18 45-6 30 1H-33Z',ink)+
        l('M-34-11L-38-26M24-10L29-26M-42-24Q-5-49 34-24Z',gold,1.7)+lamp(-11,-18,.4)),4))+
        at(204,91,1,act('ripples',6,l('M-163-8h76M-196-4h83M-131 1h37',a,1.4)))+
        fade(.82,band('roses',137,94,7,r(8,i=>at(9+i*17,99,.64,flower))));
      break;
    }
