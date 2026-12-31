    case 'christmas': {
      // A cabin, looking out into the snow through leaded glass.
      const walnut='#431c1b', copper='#bf693c', ribbon='#bc1d2b';
      sky=wall('#49241e',copper,137,15);
      const library=save('shelf',books(0,0,32)+books(0,35,34)+rect(-4,0,6,75,walnut));
      above=band('study',132,0,76,at(5,0,1,library));
      const frost=gradient('window',[[0,'#102448'],[.6,'#4679bb'],[1,'#ecdfdc']]);
      far=rect(-319,0,529,75,frost)+
        p('M-319 42l65-26 35 23 54-13 82 7 39-21 64 20 49-21 102 23 39-12v53h-529Z','#b1cce8')+
        p('M-319 55L-229 43-190 50-86 16-110 42 29 49 64 19 109 51 157 36 210 53V75H-319Z','#274370');
      const needles=save('fir',p('M0-42L-7-25-3-26-12-14-8-15-15-3H-2V0H2V-3H15L8-15 12-14 3-26 7-25Z','#132644'));
      far+=r(31,i=>at(i*16-303,76,.41+(i*17%13)*.078,needles));
      // Confine snowfall to the window. Both layers loop by one pattern height.
      const flakes=band('lightSnow',212,-101,179,p(r(23,i=>'M'+(i*41%210)+' '+(i*27%97)+'h1.6v1.6h-1.6Z'),cream));
      defs+='<clipPath id="glass"><rect x="-319" width="529" height="75"/></clipPath>';
      far+=group('clip-path="url(#glass)"',group('display="none" class="fx particles"',act('fall',12,flakes,3)+at(45,0,.86,act('fall',17,flakes,13))));
      ground=boxes(9,-324,0,66,6,76,walnut)+rect(-324,21,537,4,walnut)+
        floor(74,'#422019')+rect(-3000,74,6000,3,copper)+glow(23,71,149,69,.52,'lantern');
      const hearth=rect(-58,0,116,74,'#844330')+l(r(7,i=>'M-58 '+(67-i*10)+'h116m-27 0v-9m-57 0v9'),walnut)+
        p('M-41 74V45A41 19 0 0 1 41 45V74Z',black)+
        rect(-64,12,128,10,walnut)+rect(-63,12,126,2,copper)+
        r(2,i=>at(i?-44:32,21,.77,p('M-6 0H6V15L15 22Q16 34 8 29L-6 21Z',ribbon)+rect(-7,0,14,6,cream)))+
        flame(-17,68,.54)+flame(14,69,.38)+flame(-1,68,.76)+l('M-29 68H28',walnut,6)+
        act('pulse',3,glow(0,52,109,70,.51,'lantern'));
      mid=at(277,0,1,hearth)+rect(-340,0,12,74,walnut);
      const tree=p('M0-72L15-51 8-53 23-32 14-34 32-12 20-14 42 0 8-2 6 7H-6L-8-2-42 0-20-14-32-12-14-34-23-32-8-53-15-51Z','#06251f');
      const wires=[[-14,-50,2,-41,16,-46],[-22,-32,4,-19,23,-30],[-29,-13,2,-1,31,-12]];
      const trim=l(wires.map(([x,y,u,v,h,k])=>'M'+x+' '+y+'Q'+u+' '+v+' '+h+' '+k).join(''),gold,1.3);
      // Sample the same quadratic curves as the wires, including the outer bulbs.
      const bulbs=wires
        .map(([x,y,u,v,h,k],j)=>r(8,i=>{
          const t=(i+.5)/8, q=1-t;
          return d(Math.round(q*q*x+2*t*q*u+t*t*h),Math.round(q*q*y+2*t*q*v+t*t*k),1.85,[b,gold,a][(i+j)%3]);
        })).join('');

      mid+=at(0,76,.96,tree+trim+act('twinkle',3,bulbs)+at(0,-69,.86,act('beat',5,star+glow(0,0,21,18,.95,'lantern'))))+
        r(8,i=>at((i%2?-1:1)*(20+i*8),79,.62+i%3*.31,p('M-10 0V-14H10V0Z',i%2?ribbon:a)+l('M0 0V-16M-11-12H11',gold,2)));
      close=rect(-3000,95,6000,2,copper)+train('toyCar',0,93,.82,31,15);
      break;
    }
