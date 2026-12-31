// A 690-unit safe center within a continuous ultrawide landscape.
// SVG placements sit outside animated groups so their transforms never fight.
globalThis.ccPanorama = function(id, mixHex) {
  const parts = holidayParts(id, mixHex);
  const {name,a,b,ink,emblem,motif,star,heart,flower,leaf,clover,pine,egg,bat,cabin,tent,
    path:p,line:l,dot:d,at,repeat:r,spin} = parts;
  const gold='#ffe09a', cream='#fff7da', black='#060711';
  const seed = [...id].reduce((n,c)=>(n*31+c.charCodeAt(0))%341,17);
  const group = (attr,body)=>'<g '+attr+'>'+body+'</g>';
  const fade = (alpha,body)=>group('opacity="'+alpha+'"',body);
  const act = (kind,t,body,delay=0,style='')=>group('class="'+kind+'" style="--time:'+t+'s;--offset:-'+delay+'s;'+style+'"',body);
  const use = key=>'<use href="#'+key+'"/>';
  let defs='', sky='', above='', far='', ground='', mid='', close='', weather='';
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
  const floor = (y,c)=>p('M-3000 '+y+'H3000V101H-3000Z',c);
  const band = (key,w,y,h,shape)=>{
    defs+='<pattern id="'+key+'" x="0" y="0" width="'+w+'" height="100" patternUnits="userSpaceOnUse">'+shape+'</pattern>';
    return '<rect x="-3000" y="'+y+'" width="6000" height="'+h+'" fill="url(#'+key+')"/>';
  };
  const flock = (x,y,s=1)=>at(x,y,s,act('row',14,act('flap',1.7,
    p('M-36 0q7-5 12 1q6-6 12-4q-8 1-12 8Q-31-1-36 0M0-3q5-4 10 1q6-6 11-4Q12-3 10 1Q4-4 0-3M28 4q4-4 9 0q4-4 8-3l-8 6Z',ink)),5));
  const land = (key,x,y=80,s=1)=>at(x,y,s,landmark(key,a,b,ink));
  const mountain = ()=>fade(.5,ridge(52,62,32,4,ink))+fade(.65,ridge(65,51,19,9,ink));
  function woods(scale=1) {
    const fir = save('fir',pine+fade(.38,p('M0-48L9-29 5-30 14-18 9-19 20-4 3-6 9-10 3-16 6-19 1-25 4-29Z',b))+
      l('M-8-30L0-47 8-30M-13-20L-5-29M-18-6L-11-16',a,.54));
    return floor(76,ink)+fade(.65,band('pines',412,0,83,r(24,i=>at(11+i*17,78,.3+.1*(i*7%5),fir))))+
      plane(83,113,scale*1.16,201,fir);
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
  const lamp=(x,y,s=1)=>at(x,y,s,glow(0,0,23,18,.9,'lantern')+d(0,0,2.4,cream));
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
  // All distances are in a 100-unit-tall panorama. Screen width reveals
  // more scenery instead of stretching faces, gearwheels or lettering.
  const gradient=(key,stops,horizontal=false)=>{
    defs+='<linearGradient id="'+key+'" x2="'+(+horizontal)+'" y2="'+(+!horizontal)+'">'+
      stops.map(([at,color,alpha=1])=>'<stop offset="'+at+'" stop-color="'+color+'" stop-opacity="'+alpha+'"/>').join('')+'</linearGradient>';
    return 'url(#'+key+')';
  };
  const light=(key,color)=>'<radialGradient id="'+key+'"><stop stop-color="'+color+'"/><stop offset="1" stop-color="'+color+'" stop-opacity="0"/></radialGradient>';
  defs+=light('shine',a)+light('haze',b)+light('lantern','#ffb24b');
  gradient('sun',[[0,cream],[.61,gold],[1,a]]);
  const gradientSky=(...colors)=>floor(0,gradient('sky',colors.map((c,i)=>[i/(colors.length-1),c])));
  const dusk=(...colors)=>gradientSky(black,ink,...colors);
  const boxes=(n,x,y,dx,w,h,c)=>p(r(n,i=>'M'+(x+i*dx)+' '+y+'h'+w+'v'+h+'h-'+w+'Z'),c);
  const rect=(x,y,w,h,c)=>p('M'+x+' '+y+'h'+w+'v'+h+'h-'+w+'Z',c);
  const rot=(deg,shape)=>group('transform="rotate('+deg+')"',shape);
  const mirror=shape=>group('transform="scale(-1 1)"',shape);
  const ellipse=(x,y,w,h,color)=>'<ellipse cx="'+x+'" cy="'+y+'" rx="'+w+'" ry="'+h+'" fill="'+color+'"/>';
  const fieldStars=(y=62)=>act('twinkle',8,band('stars',441,0,y,
    p(r(26,i=>'M'+(9+i*17)+' '+(4+(i*79+seed)%(y-5))+'h1.2v1.2h-1.2Z'),cream)+at(22,26,.52,slash)));
  const clouds=(opacity=.27)=>fade(opacity,act('drift',32,cloudBank));
  const auroraGlow=(x=0)=>{gradient('curtain',[[0,b,0],[.55,a,.32],[.95,b,.9],[1,a,.33]]);return aurora(x);};
  const water=(y,c,light,x=0,w=110)=>{
    const rows=r(14,i=>'M'+(x-5-(17*i%w))+' '+(y+1+Math.floor(i*(99-y)/14))+'h'+(6+(i*7)%w));
    return floor(y,gradient('water',[[0,c],[1,black]]))+glow(x,y,w*2.7,20,.56)+
      act('ripples',7,fade(.52,band('waves',452,y,100-y,
        l(r(34,i=>'M'+(i*101%409)+' '+(1+y+i*5%(99-y))+'h'+(5+i*23%34)),light,.8))))+
      act('pulse',5,l(rows,light,1.2));
  };
  const meadow=(y,c)=>floor(y,c)+fade(.45,ridge(y+13,110,14,5,ink))+
    band('grass',167,y-9,110-y,p(r(29,i=>'M'+(i*5+7)+' 100l-5-'+(5+i*9%12)+' 5 6 2-11 1 16Z'),black));
  const leaves=(x,y,s,c)=>at(x,y,s,p('M-21-12q7-6 12 0Q-6-24 2-20Q10-25 15-15Q30-14 26-5Q23 3 10 2Q5 7-7 5Q-19 7-21 0Q-32-5-21-12',c));
  const grove=(x,y,s=1)=>at(x,y,s,p('M-6 0L-2-11-3-26-18-41-2-30 0-52 3-34 16-44 3-28 2-7 6 0Z',ink)+
    leaves(-9,-40,.76,ink)+leaves(12,-41,.77,ink)+leaves(0,-53,.76,ink)+l('M-18-58q6-11 17-8M15-54q8-1 13 6',a,1));
  const fence=(y,step,c)=>band('rail',step,0,100,p('M0 '+y+'h'+step+'v2H0ZM4 '+(y-4)+'h4v25H4ZM0 '+(y+9)+'h'+step+'v2H0Z',c));
  const hills=(y,shade)=>fade(.62,ridge(y,122,21,seed,shade))+ridge(y+18,75,13,seed+5,ink);
  const bulbs=(x,y,s,n,color)=>at(x,y,s,l('M0 0Q80 43 160 0',ink,1.9)+r(n,i=>{
    const t=(i+.5)/n;
    return d(Math.round(t*160),Math.round(86*(1-t)*t)+2,2.1,i%2?color:gold);
  }));
  const books=(x,y,h)=>at(x,y,1,rect(0,0,127,h,ink)+r(15,i=>{
    const size=h-4-i*11%8;
    return rect(4+i*8,h-size,7,size,[a,b,'#9b4134','#486767','#ab6333'][i%5]);
  })+boxes(15,5,h-8,8,5,2,gold)+rect(-2,h,132,4,'#a15b38'));
  const train=(key,x,y,s,t,offset)=>{
    const carriage=save(key,rect(-38,-13,39,12,'#b72025')+rect(-40,-16,43,3,ink)+
      boxes(6,-35,-11,6,4,6,gold)+d(-32,-1,3,black)+d(-6,-1,3,black));
    return at(x,y,s,act('railway',t,at(-16,0,1,carriage)+at(-60,0,1,carriage)+
      at(-104,0,1,carriage)+p('M-15-1V-17H-2V-11H7V-18H12V-10H17V-1Z','#a71c2c')+
      rect(-12,-14,7,6,gold)+rect(-17,-19,17,3,black)+rect(5,-20,9,3,ink)+
      r(3,i=>d(i*10-10,-1,4,black)+d(i*10-10,-1,2,gold))+lamp(16,-7,.83)+
      fade(.5,act('steam',3,d(9,-25,5,cream)+d(15,-22,3,cream))),offset));
  };
  const spectators=(y,c)=>at(0,y,1,band('crowd',209,0,100,r(17,i=>{
    const h=19+i*7%12;
    return d(6+12*i,100-h,3+i%2,c)+p('M'+(i*12)+' 100v-'+(h-6)+'q6-7 12 0V100Z',c);
  })));
  const wall=(color,edge,w=30,h=9)=>floor(0,color)+fade(.35,band('bricks',w,0,100,l(r(Math.ceil(100/h),i=>'M0 '+(i*h)+'h'+w+'m-'+(i%2?w/2:1)+' 0v'+h),edge,.8)));
  const windows=(x,y,n,w,h,c)=>at(x,y,1,rect(0,0,n*w,h,c)+boxes(n,0,0,w,3,h,ink)+
    rect(0,h-3,n*w,4,ink)+rect(0,Math.round(h*.32),n*w,2,ink)+rect(n*w,0,3,h,ink));
  const kite=(x,y,color)=>at(x,y,1,l('M0 0Q-6 13-1 24T-6 45',gold,.8)+
    p('M-10 0L0-8 10 0 0 16Z',color)+p('M0 16V-8L10 0Z',cream));
  // One scene per fragment. Keep the switch inside this call so no other
  // occasion constructs or retains a tree of SVG strings.
  switch (id) {
    /*HOLIDAY_HEADER_SCENES*/
    default: throw new RangeError('Unknown seasonal illustration: '+id);
  }
  const svg = '<svg xmlns="http://www.w3.org/2000/svg" class="wide" width="100%" height="100%" viewBox="-345 0 690 100">'+
    '<title>Crimson Core / '+name+'</title><defs>'+defs+'</defs>'+sky+above+far+ground+mid+close+weather+'</svg>';
  return {name, colors:parts.colors, svg};
};
