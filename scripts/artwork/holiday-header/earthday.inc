    case 'earthday': {
      // Slow cloud currents and reflected city light across the terminator.
      sky=gradientSky('#010717','#071932','#0f273f','#06142b');
      above=fieldStars(98)+glow(23,45,201,73,.54)+glow(52,35,73,42,.77,'haze');
      const globe=gradient('ocean',[[0,'#04152b'],[.5,'#155ea8'],[.86,'#258ec2'],[1,'#91eaff']],true);
      const shadow=gradient('terminator',[[0,ink,.69],[.53,ink,.85],[.62,ink,.25],[1,ink,0]],true);
      defs+='<clipPath id="sphere"><circle r="39"/></clipPath>';
      const coast=p('M-34-18L-27-27-21-25-17-32-8-29-13-22-20-22-25-16-20-9-11-9-13-2-18-2-25 2-32-6ZM-23 2L-9 3-4 10-11 18-10 22-19 32-19 18-24 13ZM3-23L21-34 27-28 35-23 31-18 41-12 33-1 25-13 18-9 22-5 14 0 9-8 2-5-4-12 1-14ZM2-8L15-4 14 1 19 7 9 24 5 26 2 8-3 10-7 4-4-4ZM26 18L35 12 37 20 30 26 24 25Z','#47c08f');
      const cloudsAtSea=save('weatherFront',l('M-83-20Q-63-16-37-23T-6-26M-26-18Q-9-23 2-20T34-19M-83 2Q-59 5-32 1T16 2M-79 26L-54 22-38 24M-23 24Q6 20 18 25T61 24',cream,1.9));
      mid=at(14,50,1,d(0,0,41,b)+d(0,0,40,globe)+group('clip-path="url(#sphere)"',coast+
        fade(.74,act('row',34,cloudsAtSea+at(73,13,.93,cloudsAtSea)))+
        d(0,0,40,shadow)+act('twinkle',8,p(r(52,i=>'M'+(-29+i*9%21)+' '+(-16+i*17%26)+'h1v1h-1Z'),gold))))+
        l('M-198 80Q-53 93 14 93Q166 96 279 41',b,.53);
      const satellite=rect(-6,-6,12,12,gold)+boxes(2,-31,-8,40,22,16,'#3b7ebe')+boxes(10,-31,-8,6,1,16,b)+
        p('M-9-8Q0 4 9-8Z',cream)+d(0,-11,2,a);
      close=at(-156,29,.86,act('bank',15,rot(-18,satellite)))+
        at(210,69,.61,act('bank',11,rot(25,satellite)))+
        act('meteor',15,l('M194 19L244 9',cream,1.2),6);
      break;
    }
