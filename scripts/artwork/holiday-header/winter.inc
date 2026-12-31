    case 'winter': {
      // Stone railway viaduct with snow over the keystones.
      sky=gradientSky('#0f3257','#b5d5ea','#ffb69c')+clouds(.34);
      above=sun(-64,39,28);
      far=mountain()+woods(.96);
      ground=band('viaduct',87,54,46,p('M0 54H87V100H82V89A38 27 0 0 0 5 89V100H0Z',ink)+
        l('M0 95V89A43 30 0 0 1 87 89V95M0 56H87',b,1.5)+boxes(7,3,55,12,7,2,cream));
      mid=rect(-3000,52,6000,2,cream)+train('coach',17,50,1.32,33,16.3);
      close=fade(.89,ridge(103,91,21,12,'#eefaff'))+
        p('M-221 98L-62 85 54 99 177 86 274 99V101H-221Z','#aac9f4')+
        at(81,94,.7,pine)+at(-161,94,1.33,pine);
      drift(motif,'fall',.31);
      break;
    }
