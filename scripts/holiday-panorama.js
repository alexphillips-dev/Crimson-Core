// A 690-unit safe center within a continuous ultrawide landscape.
// SVG placements sit outside animated groups so their transforms never fight.
globalThis.ccPanorama = function(id, mixHex) {
  const parts = holidayParts(id, mixHex);
  const {name,a,b,ink,emblem,motif,star,heart,flower,leaf,clover,pine,egg,bat,cabin,tent,
    path:p,line:l,dot:d,at,repeat:r,spin} = parts;
  const gold='#ffe09a', cream='#fff7da', black='#060711';
  const seed = [...id].reduce((n,c)=>n*31+c.charCodeAt(0),17)%341;
  const group = (attr,body)=>'<g '+attr+'>'+body+'</g>';
  const fade = (alpha,body)=>group('opacity="'+alpha+'"',body);
  const act = (kind,t,body,delay=0,style='')=>group('class="'+kind+'" style="--time:'+t+'s;--offset:-'+delay+'s;'+style+'"',body);
  const use = key=>'<use href="#'+key+'"/>';
  let defs='', above='', far='', mid='', close='', ground='', weather='', base='meadow', hue=b;
  function save(key,shape) {
    defs+=group('id="'+key+'"',shape);
    return use(key);
  }
  const glow = (x,y,w,h,alpha=.8,key='shine')=>'<ellipse cx="'+x+'" cy="'+y+'" rx="'+w+'" ry="'+h+'" opacity="'+alpha+'" fill="url(#'+key+')"/>';
  const ridge = (y,step,amp,phase,color)=>{
    const pts = r(Math.ceil(6000/step)+1,i=>
      'L'+(i*step-3000)+' '+Math.round(y+Math.sin(i*.68+phase)*amp*.45-Math.cos(5.87*i+seed+phase)*amp*.38+Math.sin(37*i+phase)*amp*.25+Math.cos(11.7*i+phase)*amp*.29));
    return p('M-3000 100'+pts+'V100Z',color);
  };
  const plane = (y,dx,height,shift,obj)=>r(2,i=>at(0,y,1,
    group('transform="scale('+(i?-1:1)+' 1)"', r(12,j=>at(shift+j*dx,0,+(height*(.5+(17*j+3*i)%11/20)).toFixed(2),obj)))));
  const slash = p('M0-8 1-1 6 0 1 1 0 8-1 1-6 0-1-1Z',cream);
  const horizon = c=>p('M-3000 79H3000V101H-3000Z',c);
  const band = (key,w,y,h,shape)=>{
    defs+='<pattern id="'+key+'" x="0" y="0" width="'+w+'" height="100" patternUnits="userSpaceOnUse">'+shape+'</pattern>';
    return '<rect x="-3000" y="'+y+'" width="6000" height="'+h+'" fill="url(#'+key+')"/>';
  };
  const flock = (x,y,s=1)=>at(x,y,s,act('row',14,act('flap',1.7,
    p('M-36 0q7-5 12 1q6-6 12-4q-8 1-12 8Q-31-1-36 0M0-3q5-4 10 1q6-6 11-4Q12-3 10 1Q4-4 0-3M28 4q4-4 9 0q4-4 8-3l-8 6Z',ink)),5));
  const land = (key,x,y=80,s=1)=>at(x,y,s,landmark(key,a,b,ink));
  const mountain = ()=>fade(.5,ridge(52,62,32,4,ink))+fade(.65,ridge(65,51,19,9,ink));
  function woods(scale=1) {
    const fir = save('fir',pine+l('M-8-30L0-47 8-30M-13-20L-5-29M-18-6L-11-16',a,.65));
    return fade(.6,plane(77,67,scale,128,fir))+plane(83,92,scale*1.16,202,fir);
  }
  function sun(x,y,size,night=false) {
    return glow(x,y,size*4,size*2.5,.56)+d(x,y,size,night?cream:'url(#sun)')+
      (night?fade(.25,d(x+size*.5,y-size*.3,size*.2,a)+d(x+size*.2,y-size*.45,size*.09,a)+d(x-size*.48,y+size*.34,size*.13,a)):'');
  }
  function aurora(x=0) {
    return at(x,0,1,act('wisp',9,p('M-1430 0H1560V25Q930 19 631 44T150 33Q-203 9-488 46T-1430 12Z','url(#curtain)'),3)+
      act('wisp',6.5,p('M-1100 0H1000V18Q503 5 307 29T-244 23T-1100 46Z','url(#curtain)'),8));
  }
  function city(style='metro') {
    // Build continuous roof profiles from an individual street plan.
    const w = style==='canal'?23:style==='old'?34:28;
    const block=r(19,i=>{
      const x=w*i,h=12+((i*23+seed)%((style==='metro')?36:20));
      const roof={
        canal:'h4v-4h3v-5h4v-5h3v5h3v5h3v4h3',
        old:'h3l6-9h4v-5h3v5h9l6 9h3',
        domes:'h3q0-7 11-12q11 5 11 12h3',
        metro:i%3?'h6v-4h4v-3h1v3h10v4h7':'h10v-8h2v-7h1v7h3v8h12',
        low:'l14-10 14 10'
      }[style];
      return p('M'+x+' 80v-'+h+roof+'v'+h+'Z',ink)+
        p('M'+(x+4)+' '+(83-h)+'h4v2h-4Zm9 0h6v2h-6zm-8 6h4v2h-4zm10 0h4v2h-4Z',i%2?a:gold);
    });
    return fade(.63,band('town',w*19,0,80,block))+fade(.85,band('roof',376,0,80,
      r(12,i=>p('M'+(i*32)+' 80v-'+(6+(i*13)%20)+'h34V80Z',black))));
  }
  const lamp=(x,y,s=1)=>at(x,y,s,glow(0,0,23,18)+d(0,0,2.4,cream));
  function flare(x,y,s,delay=0) {
    if (!defs.includes('id="burst"')) save('burst',spin(12,
      p('M-.8-10Q-3-33 0-47Q-1-23 .8-10M-1-50l1-4 1 4Z',gold)+
      p('M2-9Q9-25 12-35L9-24ZM13-36l2-5-1 6Z',a)));
    return at(x,y,s,act('ignite',6,l('M0 0v12',gold,1.1)+d(0,0,2,cream),delay)+
      act('burst',6,glow(0,0,48,46)+use('burst'),delay));
  }
  const ring=(x,y,s)=>at(x,y,s,'<circle class="ring" style="--time:37s" r="42" fill="none" stroke-dasharray="1 4 7 5" stroke="'+gold+'"/>');
  const sail = (x,y,s)=>at(x,y,s,act('row',17,act('bob',3,
    p('M-25-6H26L18 0H-18ZM-2-6V-43H0V-6Z',ink)+p('M-4-39Q-14-15-22-9H-4ZM2-30L18-9H2Z',cream)+p('M0-42H10L0-38Z',a)),8));
  function garland(y,dx,color=gold) {
    return at(0,y,1,band('flags',dx,0,60,l('M0 0Q'+dx/2+' 46 '+dx+' 0',ink,1.5)+r(13,i=>{
      const f=(i+.5)/13;
      return at(Math.round(dx*f),Math.round(92*f*(1-f)),.9,p('M-5 0H5L0 12Z',[color,a,b][i%3]));
    })));
  }
  function bridge(x,span=214) {
    return at(x,79,1,l('M-'+span+' 0H'+span+'M-'+span+' 0Q0-78 '+span+' 0',ink,4)+
      l('M-'+span+' -3H'+span,gold,1)+l(r(17,i=>'M'+Math.round(span*(i/9-8/9))+' 0v-'+Math.round(39*(1-((i-8)/9)**2))),ink,1.5));
  }
  function branches(shape) {
    const twig=save('twig',p('M0 1Q-15-46-55-47L-39-44-57-62-33-45-27-40-23-67-23-39-11-24Q-8-44 17-56L7-43 33-45 2-39Q-6-30-5-20L4 0Z',ink)+
      r(12,i=>at(-54+(i*23)%84,-42-(i*19)%17,.34+i%3*.15,shape)));
    return plane(90,137,1.3,192,twig);
  }
  function drift(shape,kind='fall',size=.32) {
    const obj=save('speck',shape);
    const dust=r(21,i=>at(i*23+9,6+(i*37)%87,+(size*(.5+i%4*.28)).toFixed(2),obj));
    const strip=band('weather',483,-110,320,dust);
    weather+=group('display="none" class="fx particles"',act(kind,13,strip,4)+
      at(79,0,.86,act(kind,21,strip,15)));
  }
  const flame = (x,y,s)=>at(x,y,s,glow(0,-22,58,40)+act('flicker',1.75,
    p('M0 0Q-33-8-16-38Q-14-18-7-25Q3-37-4-57Q26-40 15-21Q24-26 20-33Q32-4 0 0','#ff683d')+
    p('M0 0Q-19-5-6-24L-5-11Q5-19 2-37Q24-8 0 0',gold)+p('M0-1Q-6-9 0-16Q8-9 0-1',cream)));
  const scene=(shape,x=0,y=49,s=.9)=>at(x,y,s,shape);
  const floating = (x,y,size,shape,offset)=>at(x,y,size,act('bob',3.9,shape,offset));
  const poppy=p('M0 0C-18-6-8-15 0-8C11-17 15-3 7 0C12 12 1 10 0 6C-11 13-14 2 0 0','#fc4344')+d(0,0,3,black);
  const candle=p('M-4 0H4V-22H-4Z',cream)+p('M0 0H4V-22H0Z',a)+d(0,-26,3,gold)+glow(0,-25,21,22);
  const cloudBank=p('M-1200 24q124-4 270 2l-166 3ZM-813 32l260-6 159 5-246 4ZM-431 13l189 1-77 3ZM-320 42l240-6-54 6ZM130 28l173-5 170 6ZM592 23l383-3-182 6Z',cream);
  const night = (x=-80)=>sun(x,36,27,true)+aurora(46);
  // Scene layers are ordered sky, distant silhouettes, shoreline, subject and foreground.
  switch (id) {
    case 'newyear': {
      // A wheel at the waterfront, revolving cabins and staggered rockets.
      base='lake';
      above=flare(-165,32,.71,3)+flare(164,42,.86,5.2)+flare(-365,50,.8,1.7)+flare(366,37,.66,4);
      far=city();
      const spokes=spin(12,l('M0 0V-39',gold,.8)+d(0,-39,3,b));
      mid=at(0,45,.91,p('M-19 43L0-4 19 43H13L0 7-13 43Z',black)+ring(0,0,1)+
        act('spin',35,spokes)+d(0,0,8,ink)+scene(star,0,0,.7));
      close=sail(86,91,.48); break;
    }
    case 'countdown': {
      base='city'; far=city();
      above=glow(0,40,200,75)+flare(-300,38,.76,4)+flare(258,43,.65,2.3);
      mid=at(0,43,.93,p('M-29 62V22H29V62Z',ink)+
        l('M-29 62V22H29V62M-30 45H30M-30 59H30',a,1)+
        r(7,i=>p('M'+(i*8-26)+' 56v-6q2-4 4 0v6Z',i%2?b:gold))+ring(0,0,1)+emblem)+
        r(2,i=>at(i?144:-144,80,1,act('sweep',5,fade(.35,p('M0 0L-35-122H35Z',a)),i*5)));
      break;
    }
    case 'bastille':
      base='lake'; above=flare(74,30,.64,2.9)+flare(302,34,.8,5.2)+flare(-218,39,.85,1);
      far=city('old');
      mid=land('paris',-28,82,1.1)+bridge(364,169);
      close=at(119,91,.8,act('row',12,p('M-45-6H47L34 0H-38ZM-30-7V-14H31V-7Z',ink)+l('M-24-10H22',gold,3)));
      break;
    case 'fourth':
      base='city'; above=flare(143,43,.87,2.38)+flare(-184,42,.7,4.8)+flare(395,37,.72,3.3)+flare(-423,53,.62,.4);
      far=city('low');
      mid=land('cityhall',12,84,1.12)+at(-88,36,.6,ring(0,0,1)+act('twinkle',3,star));
      close=garland(56,138); break;
    case 'presidents':
      base='lake'; hue='#ffc294';
      above=sun(0,53,45)+flock(194,26);
      far=fade(.55,city('low'));
      mid=land('capitol',0,81,1.15)+r(2,i=>at(i?156:-156,80,1,
        p('M-5 0L-3-43 0-50 3-43 5 0Z',cream)+p('M0 0V-50L3-43 5 0Z',a)));
      close=act('ripples',6,l('M-55 83H59M-35 86H48M-44 90H26M-21 94H25M-14 97H13',gold,1.2)); break;
    case 'king':
      base='meadow'; above=sun(0,52,44)+flock(202,32);
      far=fade(.56,city('low'))+fade(.7,ridge(80,72,15,12,ink));
      mid=at(0,48,.95,act('bank',5,emblem))+r(2,i=>at(i?-152:121,55,.38,act('bob',3,emblem,i)));
      close=band('march',268,65,36,r(17,i=>at(i*16,97,.57+(i%3)*.12,d(0,-26,5,black)+p('M-8 6V-11Q-9-23 0-21Q9-23 8-11V6Z',black)))); break;
    case 'juneteenth':
      base='city'; above=glow(0,40,335,69);
      far=p('M-3000 20Q-180 80 0 45Q310 0 3000 56V100H-3000Z','#bd1937');
      mid=at(0,46,1,ring(0,0,1)+act('beat',4,emblem));
      close=fade(.84,at(0,15,1,city()))+act('twinkle',4,r(10,i=>at((i<5?-1:1)*(87+85*(i%5)),35+(i*13)%26,.52,star)));
      break;
    case 'labor': {
      base='city'; far=city('low'); above=sun(19,53,37);
      // Both gears have the same tooth pitch and move one tooth per second.
      const gear=(n,radius)=>spin(n,p('M-2-'+(radius+2)+'h4v5h-4Z',black))+
        d(0,0,radius-2,black)+d(0,0,radius*.63,a)+d(0,0,radius*.4,ink);
      mid=land('mill',-58,81,1)+at(67,51,1,ring(0,0,.8)+act('spin',16,gear(16,25.6)))+
        at(108.6,51,1,act('spin',10,gear(10,16),0,'animation-direction:reverse'));
      close=act('row',7,p('M-210 84H180L160 96H-225Z',black)+l('M-191 88H149',a,1.2));
      drift(d(0,0,2,gold),'float',.4); break;
    }
    case 'valentine': {
      base='lake'; far=fade(.45,city())+bridge(0,170);
      const balloon=save('balloon',heart+l('M-3 6L-1 11H1L3 6',gold,.5)+p('M-2 11H2V14H-2Z',ink)+l('M-7-2q0-4 4-3',cream,.7));
      mid=at(-16,28,2.45,act('beat',2.9,balloon,1))+at(28,37,1.7,act('bob',4,balloon))+
        r(6,i=>floating((i%2?-1:1)*(116+i*69),19+11*(i%4),.62+i%3*.21,balloon,i));
      above=ring(-19,28,.66)+glow(-19,28,134,57);
      drift(heart,'float'); break;
    }
    case 'kingsday':
      base='lake'; far=city('canal'); mid=land('canal',-76,82,1)+land('canal',163,82,.74);
      above=garland(-3,143,a);
      close=at(45,89,1,act('row',14,p('M-57-11H57L43 0H-40Z',ink)+l('M-45-8H48',a,3)+scene(emblem,0,-25,.5),6));
      break;
    case 'australia':
      base='lake'; above=flare(98,32,.64,2.5)+scene(act('twinkle',6,emblem),-168,35,.84);
      far=fade(.66,city());
      mid=land('sydney',-5,80,1.15)+sail(-160,84,.8)+sail(202,94,.55); break;
    case 'canada':
      base='lake'; above=sun(-91,39,26)+flock(195,25); far=mountain()+woods(.93);
      mid=scene(act('sway',4,emblem),0,44,.87)+r(4,i=>at((i%2?1:-1)*(118+87*i),40,.7,act('toss',9,leaf,i*2)));
      close=at(67,92,1,act('row',16,p('M-42-8Q-9 1 44-8L31 0H-29Z',black)+l('M-9-16L6 2',gold,2)));
      break;
    case 'fathers':
    case 'joint': {
      base='lake'; above=id==='joint'?scene(act('beat',4,parts.blaze),-50,31,.71):night(-76);
      far=id==='joint'?p('M-3000 63Q-300 82-61 41T530 73L3000 48V82H-3000Z','#b51f3a')+
        fade(.62,city())+plane(82,88,1.05,155,pine):mountain()+woods(1.27);
      mid=p('M-154 86L-73 70H49L117 90H-174Z',ink)+scene(tent,id==='joint'?6:-12,53,.94)+flame(45,78,.49);
      close=act('rise',5,at(49,52,1,slash));
      drift(d(0,0,2,gold),'float',.5); break;
    }
    case 'patrick': {
      base='meadow';
      above=at(-28,88,1,fade(.52,act('pulse',8,r(5,i=>'<path d="M-'+(110-4*i)+' 0a'+(110-4*i)+' '+(79-4*i)+' 0 0 1 '+(220-8*i)+' 0" stroke="'+['#ff878f',gold,a,'#7af2ea','#cab7ff'][i]+'" stroke-width="4" fill="none"/>'))));
      far=mountain(); mid=scene(act('sway',3,emblem),-4,45,.96)+scene(cabin,-154,79,.8)+
        at(78,76,1,p('M-18-18H18Q22 3 0 3Q-22 3-18-18Z',black)+act('twinkle',2,r(7,i=>d(-12+i*4,-18-i%3*2,3,gold))));
      drift(clover,'float',.38); break;
    }
    case 'easter':
      base='garden'; above=sun(0,49,40); far=fade(.66,ridge(72,84,13,6,ink));
      mid=at(0,81,.84,act('bunny',4.3,scene(emblem,0,-35,1)))+
        r(10,i=>scene(egg,(i%2?1:-1)*(83+i*38),73+i%2*9,.5+i%3*.16));
      close=branches(flower); drift(flower,'float',.28); break;
    case 'mothers':
      base='garden'; above=glow(8,41,290,62); far=branches(heart);
      mid=scene(act('bloom',6,emblem),0,44,1.07)+r(4,i=>floating((i%2?1:-1)*(112+i*54),31+i*7,.7+i%2*.3,heart,i));
      close=p('M-46 61L0 99 46 61 12 72 0 62-12 72Z',b)+at(0,75,1,heart);
      drift(heart,'float'); break;
    case 'spring':
      base='garden'; above=sun(46,43,33); far=fade(.7,ridge(70,75,12,9,ink))+branches(motif);
      mid=at(-55,82,1,act('sway',4,l('M0 2q14-48-35-61M-10-40l19-14M-7-34l-38 2',ink,3)+
        r(6,i=>scene(act('bloom',5,motif,i),-44+(i*23)%54,-61+(i*17)%30,.9))));
      close=at(52,42,1,act('bank',3,act('flap',1.4,p('M0 0Q-40-40-27-5Q-17 9 0 0Q36-37 28-5Q20 7 0 0Z',a))+l('M0-8V8',ink,2)));
      drift(motif,'fall',.33); break;
    case 'midsummer': {
      base='garden'; above=sun(53,52,39)+flock(-200,28);
      far=fade(.56,ridge(68,74,17,5,ink));
      const wreath=save('wreath',spin(9,at(0,-14,.47,motif)));
      mid=l('M0 88V12M-42 27H42',ink,4)+act('twinkle',4,l('M-41 26H41M0 18V87',gold,1.5))+
        at(-34,27,1,act('sway',3,at(0,18,1,wreath)))+at(34,27,1,act('sway',4,at(0,18,1,wreath)))+
        scene(motif,0,15,1.22)+r(2,i=>at(i?149:-149,78,.55,cabin));
      drift(motif,'float',.28); break;
    }
    case 'anzac': {
      base='lake'; hue='#fe8759'; above=sun(-23,73,41)+flock(225,34);
      far=fade(.68,ridge(69,126,18,2,ink));
      mid=p('M-128 92L-56 81H-16V75H-9L-5 26H5L9 75H16V81H58L150 92Z',black)+
        l('M-5 28L-9 74H9',gold,1)+at(0,68,.72,poppy);
      const stem=save('red',l('M0 0Q-7-10 0-16','#122726',2)+at(0,-16,.54,poppy));
      close=at(0,100,1,act('twinkle',8,band('anzac',371,-29,32,r(16,i=>at(i*23+8,100,.26+(i*19%11)*.09,stem)))));
      break;
    }
    case 'memorial':
      base='meadow'; above=glow(0,24,185,64); far=fade(.52,ridge(69,81,24,7,ink));
      mid=p('M-41 86V78H-24V70H-17V59H17V70H24V78H41V86Z',ink)+
        l('M-41 78H41M-24 70H24M-18 60H18',b,1)+flame(0,59,.83);
      close=at(-85,84,1,act('twinkle',5,r(7,i=>at(55*i-86,0,.35+i%3*.15,candle))));
      drift(d(0,0,1.5,gold),'float'); break;
    case 'remember':
      base='meadow'; above=glow(25,53,300,64); far=fade(.35,ridge(72,116,29,1,ink));
      mid=at(0,82,1,scene(candle,0,0,1.95)+flame(0,-43,.47)+
        r(2,i=>at(i?30:-30,0,1,candle+flame(0,-22,.3))));
      close=at(-42,79,1.6,act('sway',6,poppy))+at(53,42,1,act('toss',13,poppy,7));
      drift(poppy,'fall',.23); break;
    case 'veterans':
      base='lake'; above=sun(0,48,35)+flock(-219,30);
      far=mountain(); mid=at(0,47,1,ring(0,0,.98)+act('sway',6,scene(emblem,0,0,.92)));
      close=r(2,i=>at(i?-112:112,81,1,l('M0 1V-57',ink,2)+
        at(0,-56,1,act('twinkle',6,p('M0 0C21-9 26 8 48 0V24C23 32 24 14 0 24Z',i?b:a)+l('M0 11C21 2 26 19 48 11',cream,2)))));
      break;
    case 'halloween': {
      base='mist'; above=sun(-42,39,32,true);
      far=fade(.5,ridge(63,58,28,1,ink))+branches(bat);
      const wings=save('wings',bat);
      mid=land('castle',45,80,1.12)+at(-27,32,1,act('glide',14,act('flap',.8,
        scene(wings,-47,1,.8)+scene(wings,-15,-2,.46)+scene(wings,17,4,.68)),6));
      close=scene(emblem,-66,73,.58)+scene(emblem,137,78,.38)+at(-66,73,.58,act('twinkle',2,l('M-23-6l8 3M23-6l-8 3',gold,1.6)));
      drift(d(0,0,1.7,a),'float'); break;
    }
    case 'thanksgiving': {
      base='field'; above=sun(-43,47,31);
      far=fade(.62,ridge(69,76,23,9,ink))+branches(leaf);
      mid=scene(cabin,42,76,1.28)+at(57,29,1,act('steam',5,fade(.54,d(0,0,6,cream)+d(-9,-3,4,cream)),2));
      close=scene(emblem,-16,70,.74)+scene(emblem,-67,79,.43)+at(73,46,1,act('toss',7,leaf,3));
      drift(leaf); break;
    }
    case 'harvest': {
      base='field'; above=sun(-26,52,36); far=fade(.62,ridge(64,139,13,1,ink));
      const blades=spin(4,p('M-1 0V-36H5V-8Z',ink)+l('M-1-35H5M-1-25H5M-1-15H5',gold,.8));
      mid=at(21,38,1,p('M-16 46L-9 0 0-8 9 0 16 46Z',ink)+p('M-3 38V27H3V38Z',gold)+
        act('spin',21,blades)+d(0,0,3,a));
      close=at(-61,89,.85,act('sway',4,scene(emblem,0,-32,1)))+flock(174,22);
      drift(leaf,'fall',.22); break;
    }
    case 'october': {
      base='mist'; above=sun(-17,39,30)+flock(62,22,.87);
      const butte=save('mesa',p('M-71 0L-42-8-31-21-22-22-18-47-16-52H11L14-48 17-25 24-20 28-11 53-4 76 0Z',ink)+
        fade(.79,p('M-16-52H11L14-48 17-25 24-20 28-11 53-4 27-7 13-17 9-43 8-24 4-47Z',b))+
        fade(.45,l('M-9-48L-14-18M-29-15H11M1-39V-23M-20-7H23',a)));
      far=fade(.56,ridge(74,44,14,5,ink)+plane(71,84,.72,162,butte));
      mid=at(-115,72,.85,butte)+at(105,74,1.16,butte)+at(146,73,.68,butte)+
        p('M-3000 68H-163L-55 74-8 70 114 71 207 67H3000V100H-3000Z',ink)+
        fade(.67,p('M-148 70L-24 72Q32 72 2 76L-26 79Q-39 81 81 83L16 93H-22L42 84Q-115 82-11 76L5 74Z',b));
      const shrub=save('sage',p('M0 0L-11-11-4-8-4-15 0-9 6-18 6-6 13-10 5 0Z',black));
      close=fade(.87,ridge(94,35,10,21,black))+plane(94,67,1.4,89,shrub);
      break;
    }
    case 'winter':
      base='snow'; above=night(68); far=mountain()+woods(1.43);
      mid=at(-15,42,.93,act('spin',48,emblem))+r(2,i=>floating(i?-103:145,i?51:26,.42,motif,i));
      drift(motif,'fall',.39); break;
    case 'eve': {
      base='snow'; above=sun(-23,38,31,true); far=fade(.52,ridge(67,71,24,6,ink))+woods(1.2);
      const deer=save('deer',p('M-9 0L4-2 8-9H14L9-5 7 2 5 4 11 10 5 9 0 4-7 4-15 8-12 4-7 2Z',black)+
        l('M10-7L6-14M8-10L3-11M-4 2L-9 10',black,1.3));
      const sleigh=p('M-68-8Q-57-5-42-6L-39-10Q-38-3-47 1H-63ZM-59-7L-54-19-48-6Z',black)+d(-52,-13,4,black)+
        l('M-68 3H-41L-36 0M-43-5Q-30 10 10-6L43-12',black,1.4)+at(-15,-3,.8,deer)+at(10,-6,.8,deer)+at(38,-12,.8,deer)+d(49,-19,1.5,'#ff4234');
      mid=at(0,45,1,act('glide',23,act('bank',4,sleigh,2),11,'--from:-530px;--to:525px;--up:12px;--down:-15px'));
      close=r(5,i=>at(i*65-161,87,.42+i%3*.17,cabin+lamp(0,-12,.9)))+act('twinkle',4,scene(star,79,15,.82));
      drift(d(0,0,1.9,cream),'fall',.53); break;
    }
    case 'christmas': {
      base='snow'; above=aurora()+glow(0,41,160,68); far=woods(1.04);
      const needles=p('M0-72L15-51 8-53 23-32 14-34 32-12 20-14 42 0 8-2 6 7H-6L-8-2-42 0-20-14-32-12-14-34-23-32-8-53-15-51Z','#06251f');
      const wires=[[-14,-50,2,-41,16,-46],[-22,-32,4,-19,23,-30],[-29,-13,2,-1,31,-12]];
      const trim=l(wires.map(([x,y,u,v,h,k])=>'M'+x+' '+y+'Q'+u+' '+v+' '+h+' '+k).join(''),gold,1.3);
      // Sample the same quadratic curves as the wires, including the outer bulbs.
      const bulbs=wires
        .map(([x,y,u,v,h,k],j)=>r(8,i=>{
          const t=(i+.5)/8, q=1-t;
          return d(Math.round(q*q*x+2*t*q*u+t*t*h),Math.round(q*q*y+2*t*q*v+t*t*k),1.85,[b,gold,a][(i+j)%3]);
        })).join('');
      mid=at(0,82,1,needles+trim+act('twinkle',3,bulbs)+at(0,-69,1,act('beat',5,star+glow(0,0,18,18))))+
        r(4,i=>at((i%2?-1:1)*(98+i*64),78,.52+i*.14,cabin+lamp(8,-9,.9)));
      close=r(6,i=>at((i%2?-1:1)*(19+i*7),89,.56+i%3*.24,p('M-10 0V-14H10V0Z',i%2?a:b)+l('M0 0V-16M-11-12H11',gold,2)));
      drift(d(0,0,2,cream),'fall',.67); break;
    }
    case 'lights':
      base='lake'; above=aurora()+act('meteor',12,l('M314 6l66-12',cream,1.5),11);
      far=mountain()+woods(.86);
      mid=at(0,37,1,act('spin',58,emblem))+r(2,i=>at(i?-116:122,33,1,act('twinkle',6,slash+glow(0,0,37,23),i*3)));
      drift(motif,'float',.22); break;
    case 'matariki':
      base='lake'; above=aurora(-140);
      far=mountain(); mid=land('marae',44,81,.8)+at(-70,35,.93,act('twinkle',5,emblem))+
        at(-210,20,1,act('meteor',18,l('M0 0l87-12',cream,1),16));
      break;
    case 'midautumn':
      base='lake'; above=glow(0,37,160,84);
      far=mountain()+land('pagoda',-156,81,.79)+branches(leaf);
      mid=at(0,44,1.13,emblem)+sail(122,89,.62);
      close=at(-15,17,1,act('row',24,fade(.57,p('M-164 9Q-93 3-78 6Q-56-8-43 6L10 10ZM9 28Q46 23 65 25Q82 13 103 25L164 29Z',cream))));
      drift(leaf,'fall',.2); break;
    case 'lunar': {
      base='lake'; far=mountain()+land('pagoda',66,80,1.12)+land('pagoda',-195,80,.72);
      above=flare(210,35,.8,3)+sun(-38,44,31);
      const parade=save('redlamp',motif+glow(0,0,14,15));
      mid=at(-48,36,1,act('sway',4,scene(emblem,0,0,.79)));
      close=at(0,67,1,act('row',13,r(12,i=>at(i*43-260,Math.round(3*Math.sin(i)),.65,parade))));
      drift(d(0,0,2,gold),'float'); break;
    }
    case 'lanterns': {
      base='lake'; above=sun(96,31,20,true); far=mountain();
      const lamp=save('paper',glow(0,0,26,23)+motif);
      mid=at(0,0,1,act('sway',4,at(0,40,1,emblem)+l('M0 0V13',gold)));
      for (let i=0;i<5;i++) mid+=at(i%2?55:-55,50,1,act('glide',11+i,
        r(5,j=>at((i%2?1:-1)*(i*24+j*114),j*7%29,.45+(i+j)%4*.16,lamp)),i*3,'--from:-13px;--to:20px;--up:46px;--down:-98px'));
      break;
    }
    case 'diwali':
      base='lake'; far=fade(.5,city('domes'))+land('palace',0,79,1.13);
      above=flare(-183,31,.6,2.8)+flare(192,37,.77,4.6);
      mid=at(0,79,.53,act('flicker',2.6,emblem))+
        r(2,i=>at(0,85,1,act('twinkle',2.9,r(8,j=>at((i?1:-1)*(48+j*44),0,.79,motif+glow(0,0,29,24))),i*1.5)));
      drift(d(0,0,1.6,gold),'float'); break;
    case 'muertos':
      base='garden'; far=fade(.54,city('old')); above=garland(-5,197);
      mid=scene(emblem,0,47,1.05)+r(2,i=>at(i?79:-79,84,1,act('flicker',2.2,candle+flame(0,-22,.36),i)));
      close=r(13,i=>at(i*21-126,84+i%3*3,.65+i%2*.31,motif));
      drift(motif,'float',.25); break;
    case 'bonfire':
      base='mist'; above=flare(-156,36,.72,2.1)+flare(192,33,.62,4.2);
      far=mountain()+woods(1.4);
      mid=scene(act('flicker',2.6,emblem),0,51,1.08)+flame(-6,79,.75)+
        at(4,24,1,act('steam',4,fade(.4,d(0,0,10,ink)+d(-8,-4,9,ink))));
      close=l('M-43 89L38 76M38 89L-43 76',black,6);
      drift(p('M-1 0L1-7 1 0Z',gold),'float',.58); break;
    case 'carnival':
      base='city'; far=city('old'); above=garland(-4,155);
      mid=at(0,48,1,act('bank',3,emblem))+
        r(2,i=>at(i?107:-107,82,1,act('sweep',3.6,fade(.54,p('M0 0L-29-93H29Z',i?b:a)),i*4)));
      drift(motif,'fall',.57); break;
    case 'festive':
      base='city'; far=city('domes'); above=flare(-91,39,.76,3.1)+flare(94,31,.59,5)+flare(282,43,.8,1.4)+flare(-365,29,.6,4.3);
      mid=scene(act('spin',24,emblem),0,38,.81);
      close=garland(59,133); drift(star,'fall',.24); break;
    case 'heritage':
      base='mist'; above=sun(0,45,37)+flock(-113,21);
      far=fade(.45,city('old'))+fade(.79,ridge(74,78,24,3,ink))+
        r(2,i=>at(i?70:-70,79,1,p('M-6 0L-4-30H4L6 0ZM-7-33H7V-30H-7Z',ink)+l('M-2-26V-4',a)));
      close=fade(.85,r(2,i=>at(i?205:-205,86,1,act('twinkle',4,r(6,j=>at((i?1:-1)*j*35,0,1,
        p('M-9 0V-17H9V0Z',ink)+d(0,-18,3,cream)+glow(0,-18,15,17))),i*2))));
      mid=scene(emblem,0,46,1.07)+l('M-139 84H139M-99 79H99',gold,2)+
        r(2,i=>at(i?111:-111,82,.56,p('M-4 0V-36H4V0Z',black)+flame(0,-35,.58)));
      break;
    default: throw new RangeError('Unknown seasonal illustration: '+id);
  }
  const white = '#fff5dc';
  const gradient=(key,x,y,colors)=>'<linearGradient id="'+key+'" x2="'+x+'" y2="'+y+'">'+colors.map(([offset,color,alpha=1])=>'<stop offset="'+offset+'" stop-color="'+color+'" stop-opacity="'+alpha+'"/>').join('')+'</linearGradient>';
  const radial=(key,color)=>'<radialGradient id="'+key+'"><stop stop-color="'+color+'"/><stop offset="1" stop-color="'+color+'" stop-opacity="0"/></radialGradient>';
  defs+=gradient('sky',0,1,[[0,black],[.27,ink],[.67,a],[.83,hue],[1,ink]])+
    gradient('sun',0,1,[[0,cream],[.77,hue],[1,a]])+
    gradient('curtain',0,1,[[0,b,0],[.55,a,.32],[.95,b,.9],[1,a,.33]])+
    gradient('pool',0,1,[[0,ink],[.4,black],[1,ink]])+
    radial('shine',a)+radial('haze',b);
  const sky=p('M-3000 0H3000V100H-3000Z','url(#sky)')+glow(0,51,829,56,.42,'haze')+
    act('twinkle',6,band('stars',441,0,54,r(22,i=>d(9+i*20,4+(i*79+seed)%43,i%5?.5:1,white))+at(22,26,.52,slash)))+
    fade(.27,act('drift',32,cloudBank));
  if (base==='lake') {
    const waves=band('waves',520,78,22,r(30,i=>p('M'+(i*123%474)+' '+(79+i*7%21)+'h'+(5+i*23%43)+'l-11 1Z',i%3?b:a)));
    ground=horizon('url(#pool)')+glow(0,81,352,16,.44)+fade(.55,act('ripples',6,waves))+
      act('pulse',5,l(r(9,i=>'M-'+(36-(i*13%23))+' '+(81+i*2)+'h'+(28+i*23%33)),gold,.72));
  } else if (base==='city') {
    ground=horizon(black)+band('river',213,84,8,r(12,i=>d(4+i*17,87+(i%3)*2,1,i%3?a:b)))+
      at(0,92,1,act('row',4,l('M-978 0h193M-375-2h124M117 0h72M516 0h122',a,1.6)));
  } else if (base==='snow') {
    ground=horizon(ink)+fade(.46,p('M-3000 91Q-300 73 0 89Q330 79 3000 91V100H-3000Z',a))+
      fade(.78,p('M-3000 97Q-320 102 0 92T3000 95V100H-3000Z',ink));
  } else if (base==='field') {
    ground=horizon(ink)+band('crop',251,68,32,r(20,i=>at(i*13,100,.74+i%5*.14,
      p('M0 0L-4-23 1-4 6-18Z',i%3?a:gold))));
  } else {
    ground=horizon(ink)+glow(0,84,340,18,.45)+fade(.65,ridge(94,69,8,6,black));
    if (base==='mist') close+=fade(.24,act('drift',18,
      p('M-1250 88L-281 77 27 88 398 71 805 88 1411 79V98H-1321Z',b)));
    if (base==='garden') {
      const bloom=save('bloom',flower);
      close+=band('flowers',319,75,25,r(18,i=>at(7+i*17,96-(i*7%14),.25+i%3*.16,bloom)));
    }
  }
  const svg = '<svg xmlns="http://www.w3.org/2000/svg" class="wide" width="100%" height="100%" viewBox="-345 0 690 100">'+
    '<title>Crimson Core / '+name+'</title><defs>'+defs+'</defs>'+sky+above+far+ground+mid+close+weather+'</svg>';
  return {name, colors:parts.colors, svg};
};
