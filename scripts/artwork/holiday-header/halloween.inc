    case 'halloween': {
      sky=gradientSky('#110a22','#7f3eba','#ed7085',ink);
      above=sun(-42,39,32,true)+clouds(.36)+fieldStars(34);
      far=fade(.5,ridge(63,58,28,1,ink))+branches(bat);
      const wings=save('wings',bat);
      const slab=save('marker',p('M-8 0V-21Q0-32 8-21V0Z',black)+
        l('M-8-18Q2-30 7-20M-5-15H4M0-20V-8',b,1));
      ground=ridge(86,58,13,5,ink)+plane(95,49,1.36,109,slab);
      mid=land('castle',45,80,1.12)+at(-27,32,1,act('glide',14,act('flap',.8,
        scene(wings,-47,1,.8)+scene(wings,-15,-2,.46)+scene(wings,17,4,.68)),6))+
        p('M-71 86Q-2 68 74 77L131 100H-126Z',black)+
        p('M35 76C-23 85 71 94-23 98H7C86 93-8 86 43 76Z','#53375a')+
        fade(.57,at(35,54,1,act('blink',4,glow(0,0,35,34))));
      close=scene(emblem,-66,73,.58)+scene(emblem,137,78,.38)+at(-66,73,.58,act('twinkle',2,l('M-23-6l8 3M23-6l-8 3',gold,1.6)))+
        at(-129,96,1,rot(-14,slab))+fade(.41,at(0,67,1,act('row',15,cloudBank)));
      drift(d(0,0,1.7,a),'float');
      break;
    }
