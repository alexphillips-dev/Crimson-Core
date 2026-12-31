    case 'chuseok': {
      sky=gradientSky('#231434','#993945','#ec8542','#52302d');
      above=sun(-62,41,32,true)+fieldStars(44)+clouds(.21);
      far=hills(53,'#712744')+plane(74,61,.98,143,save('maple',grove(0,0,.88)));
      ground=floor(74,'#8d471e')+fade(.9,ridge(88,72,15,2,ink));
      const hanok=save('hanok',rect(-42,-36,84,36,'#853b22')+
        windows(-34,-34,5,13,32,'#ffa438')+boxes(9,-32,-30,7,1,25,ink)+
        p('M-63-43Q-30-36-24-56H24Q36-33 63-43L47-32H-47Z',black)+
        l('M-66-43Q0-30 66-43M-26-55Q0-49 26-55',b)+
        l('M-23-52L-29-41M-15-50L-18-40M15-51L21-39M20-50L29-41M0-52V-41',a)+
        rect(-49,-4,98,5,black)+rect(-51,1,102,5,ink));
      mid=at(44,76,1.01,hanok)+at(126,77,.56,hanok)+
        at(85,21,1,act('steam',8,fade(.63,d(0,0,4,a)+d(-8,-2,5,b)),2))+
        at(84,70,1,rect(-3,-48,7,48,ink)+rect(-5,-50,11,4,black))+
        at(-67,47,1,act('row',17,fade(.57,p('M-94 10L-42 6Q-31-5-11 6H26L52 10Z',cream))));
      const stalk=save('rice',p('M0 0Q0-39 13-24Q4-28 0 0M2 0Q-15-11-15-24Q-7-20 2 0Z',a)+
        ellipse(12,-22,2,5,gold)+l('M7-26L8-19M4-24L5-17',gold,1.6));
      close=r(4,i=>at((i%2?-1:1)*(78+39*i),101,1.05+i*.1,
        act('sway',4+i,r(6,j=>at(-16+j*7,0,.6+j%3*.2,stalk)),i)));
      drift(motif,'fall',.32);
      break;
    }
