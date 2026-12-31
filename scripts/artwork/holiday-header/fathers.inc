    case 'fathers': {
      sky=dusk('#5c82a0','#fda465')+fieldStars(38);
      above=sun(-120,21,15,true)+clouds(.18);
      far=mountain()+woods(1.3);
      ground=water(74,'#357096','#bdd8ed',-112,52)+
        p('M-3000 75H-298L-155 83-279 92H-109V88H-77V91H71V83L39 76 93 60 239 61H3000V105H-3000Z',ink);
      mid=at(104,52,1.05,tent)+flame(48,81,.46)+
        l('M25 76L-33 48Q-70 35-92 47L-94 77',black,1.7)+d(24,74,5,gold)+
        rect(-61,80,99,5,'#603940')+boxes(4,-55,84,24,4,12,ink);
      close=at(-94,77,1,act('cast',5,d(0,0,3,'#ff493c')+rect(-3,0,6,3,cream)))+
        at(-133,81,1,act('ripples',4,l('M27 2h22M18 6h33M71 0h19',a,1)))+
        at(46,53,1,act('rise',5,slash))+at(178,78,1.69,pine)+at(-217,81,1.51,pine);
      drift(d(0,0,2,gold),'float',.36);
      break;
    }
