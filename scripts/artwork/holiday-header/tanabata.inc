    case 'tanabata': {
      // Hanging wishes on bamboo frame the two stars on either bank.
      sky=gradientSky(black,'#192669','#684caa','#31749a');
      const river=gradient('milkyway',[[0,b,0],[.35,a,.32],[.55,cream,.42],[.8,b,.27],[1,b,0]],true);
      above=p('M-221 0Q-52 78 98 100H292Q80 82-47 0Z',river)+fieldStars(86)+
        act('twinkle',11,p(r(82,i=>'M'+(i*3-128)+' '+(Math.floor((i*3-20)*.37)+i*43%26)+'h1.4v1.4h-1.4Z'),cream));
      far=hills(79,'#271142');
      const bamboo=save('bamboo',rect(-4,-99,8,100,'#104c47')+
        p('M-3-68Q-29-71-44-85Q-19-85-3-68M2-58Q11-81 39-84Q30-66 2-58M2-37Q10-51 25-51Q21-42 2-37M-2-26Q-24-45-35-41L-2-19',ink)+
        l('M-5-68H5M-5-42H5M-5-18H5M-3-42L-41-63M3-55L34-71',ink,2));
      ground=plane(101,77,1.58,152,bamboo)+at(-97,100,1,rot(16,bamboo))+at(108,100,1,rot(-12,bamboo));
      const wish=save('wish',l('M0 0V8',cream,.7)+rect(-6,8,12,31,'currentColor')+
        l('M-4 10H4M0 14V23M2 24V29M-3 28V32',ink,1));
      mid=r(8,i=>at((i%2?1:-1)*(68+34*(i>>1)),i%3*8,1,group('color="'+[a,b,gold,'#ff868d'][i%4]+'"',
        l('M0 0V-21',cream,.83)+act('streamer',3+i*.4,wish,i*1.2))))+
        at(-36,55,1,act('twinkle',5,glow(0,0,53,38)+at(0,0,1.75,slash)))+
        at(35,28,1,act('twinkle',4,glow(0,0,44,31,.91,'haze')+at(0,0,1.73,star)))+
        act('meteor',15,l('M-100 28l79-22',cream),6);
      drift(motif,'fall',.2);
      break;
    }
