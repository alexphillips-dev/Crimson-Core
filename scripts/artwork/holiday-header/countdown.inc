    case 'countdown': {
      sky=dusk('#7d375d','#ed9b61')+clouds(.16);
      far=city()+p('M-390 72L-151 59-53 76 0 73 163 57 350 74V90H-390Z',black);
      ground=floor(78,'#160d25')+glow(-1,92,276,21,.42)+
        l(r(16,i=>'M'+(i*41-315)+' 100L'+(i*17-133)+' 80'),ink,1.5);
      above=glow(0,40,200,75)+flare(-300,38,.76,4)+flare(258,43,.65,2.3);
      mid=at(0,43,.93,p('M-29 62V22H29V62Z',ink)+
        l('M-29 62V22H29V62M-30 45H30M-30 59H30',a,1)+
        r(7,i=>p('M'+(i*8-26)+' 56v-6q2-4 4 0v6Z',i%2?b:gold))+ring(0,0,1)+emblem)+
        r(2,i=>at(i?144:-144,80,1,act('sweep',5,fade(.35,p('M0 0L-35-122H35Z',a)),i*5)));
      close=at(-169,0,1,bulbs(-10,18,.9,12,gold))+at(32,0,1,bulbs(0,18,.9,12,a))+
        at(0,28,1,spectators(-8,black));
      break;
    }
