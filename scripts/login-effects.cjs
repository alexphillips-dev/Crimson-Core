'use strict';

// Build-time drawing tools. A scene owns its camera, lighting, silhouettes,
// foreground, clock and motion. Only the painted local SVG ships to the login.
module.exports = function tools(api) {
  const {id, a, b, ink, colors, emblem, motif, defs, roll, dot, oval, at, line, fill,
    layer, group, symbol, use, gradient, repeat, mix, light, cycle} = api;
  const dark = mix('#040615',ink,.22), night = colors.bg, paper = '#fff1cc', gold = '#ffbd51';
  const low = mix(ink,a,.2), mid = mix(ink,b,.44), pale = mix(paper,b,.43);
  const n = count => roll(count);
  const fade = layer, p = fill, l = line, e = oval, d = dot, r = repeat;
  const box = (c,x,y,w,h) => p(c,`M${x} ${y}h${w}v${h}h-${w}Z`);
  const turn = (angle,shape) => group('transform="rotate('+angle+')"',shape);
  const radial = (count,shape) => r(count,i=>turn(+(i*360/count).toFixed(2),shape));
  const tween = (type,values,t,shape,delay=0) => group('',`<animateTransform attributeName="transform" type="${type}" values="${values}" dur="${t}s" begin="-${delay}s" repeatCount="indefinite"/>`+shape);
  const drift = (x,y,t,shape) => tween('translate',`0 0;${x} ${y};0 0`,t,shape);
  const spin = (t,shape) => tween('rotate','0;360',t,shape);
  const sway = (angle,t,shape) => tween('rotate',`0;${angle};0;-${angle};0`,t,shape);
  const pulse = (t,shape,lo=.37) => group('',`<animate attributeName="opacity" values="${lo};1;${lo}" dur="${t}s" repeatCount="indefinite"/>`+shape);
  const colorRamp = (key,...colors) => {
    defs.push(gradient(key,colors.map((c,i)=>[+(i/(colors.length-1)).toFixed(3),c])));
    return 'url(#'+key+')';
  };
  const seen = new Set();
  const stamp = (key,shape) => {
    if (!seen.has(key)) {
      seen.add(key);
      defs.push(symbol(key,shape));
    }
    return (x,y,size)=>use(key,x,y,size);
  };
  const haze = 'url(#haze)', amber = 'url(#amber)', shine = 'url(#shine)';
  defs.push(light('haze',b,a),light('amber','#fff3ad','#ff7921'),light('shine',paper,b));
  // Ground contact, hatching and reed beds are provided as compound paths so
  // close foreground texture costs few nodes, even in the short-motion scene.
  const shadow=(x,y,w,h)=>{
    if(!seen.has('shade')){
      defs.push(light('shade',dark,dark));
      seen.add('shade');
    }
    return e('url(#shade)',x,y,w,h);
  };
  const grain=(x,y,w,h,count,c=paper)=>fade(.25,l(c,r(count,()=>
    'M'+(x+n(w))+' '+(y+n(h))+'l'+(3+n(36))+' -'+n(4)),1.8));
  const brush=(x,y,w,h,count,c)=>p(c,r(count,()=>{
    const dx=n(h*.6)-Math.floor(.3*h), dy=n(h*.84)+Math.floor(.16*h);
    return 'M'+(x+n(w))+' '+(y+n(16))+'q'+n(7)+' -'+Math.floor(.63*dy)+' '+dx+' -'+dy+'l'+(4+n(7)-dx)+' '+dy+'Z';
  }));
  const glow = (x,y,radius,c=paper) => d(amber,x,y,radius)+d(c,x,y,radius*.14);
  const star = stamp('star',p(paper,'M-1-1 0-11 1-1 8 0 1 1 0 11-1 1-8 0Z'));
  const sky = (top,mid,end,y=1080) => box(colorRamp('sky',top,mid,end),0,0,1920,y);
  const moon = (x,y,size,c=paper) => d(shine,x,y,size*2)+d(c,x,y,size);
  const stars = (count=100,height=575) => pulse(5.3,l(pale,r(count,()=>`M${n(1920)} ${n(height)}h${1+n(3)}`),2.7)+
    r(15,()=>star(680+n(1240),n(height),.4+n(11)/10)));
  const mist = (y,color,w,h,t) => fade(.32,drift(w,-8,t,p(color,r(13,()=>`M${n(2200)-350} ${y+n(h)}l${30+n(366)} -${n(22)} ${n(237)} 10Z`))));
  // Each peak has broken shoulders, receding spurs and its own valley floor.
  const ridge = (y,depth,c,width=182) => {
    let ridge='',sun='',shade='',x=-241,base=y-n(depth/4);
    while(x<1920) {
      const span=Math.round(width*.83)+n(width*.88);
      const peak=x+Math.round(span*.28)+n(span*.43), high=y-depth-n(depth*.61);
      const foot=x+span, end=y-n(depth*.59);
      const edge=(x0,y0,x1,y1)=>{
        let part='';
        for(let step=1;step<9;step++) {
          const t=(step+n(51)/100)/9;
          part+=' '+Math.round(x0+t*(x1-x0))+' '+(Math.round(y0+t*(y1-y0))+n(21)-10);
        }
        return part+' '+x1+' '+y1;
      };
      const up=edge(x,base,peak,high), down=edge(peak,high,foot,end);
      ridge+=up+down;
      const spur='L'+(peak-17)+' '+(high+35)+'l38 19-8 33 33 35';
      sun+='M'+peak+' '+high+'L'+down+'L'+(peak+101)+' '+y+' '+(peak+45)+' '+y+'L'+(peak+46)+' '+(high+122)+'l-33-35 8-33-38-19Z';
      shade+='M'+x+' '+base+'L'+up+spur+'L'+(peak-7)+' '+(high+103)+'l-55-22-1-26Z';
      x=foot; base=end;
    }
    return p(c,'M-241 '+y+'L'+ridge+'V1080H-241Z')+fade(.13,p(pale,sun))+fade(.12,p(dark,shade));
  };
  const hills = (y,c,depth) => p(c,`M-90 ${y}q290 -${depth} 570 0t506 0t484 0t520 0V1080H-90Z`);
  const wood = (x,y,w,height,c,count=24) => {
    const tree=stamp('fir'+c.slice(1),p(c,'M-2 0V-10L-23-5-19-11-30-7-17-26-25-23-13-36-26-30-11-50-19-46-8-61-17-58-6-81-10-77 0-107 10-74 5-78 18-53 11-59 17-40 22-36 14-39 25-21 17-27 30-7 14-13 18-7 2-13V0Z'));
    return r(count,i=>tree(Math.round(x+w*i/count),y+n(12),(.2+n(80)/100)*height/100));
  };
  const water = (y,col,where,w=185) => {
    const gap=1080-y;
    return box(colorRamp('tide',col,ink,dark),0,y,1920,gap)+
      fade(.38,e(haze,where,y,w*2,Math.floor(gap*.94)))+
      fade(.38,l(mid,r(70,()=>`M${n(1920)} ${y+n(gap)}h${22+n(190)}`),2))+
      r(2,i=>fade(.64,drift(i?17:-22,i?-3:2,5+i,p(i?a:paper,r(25,()=>{
        const x=where+n(w)-w/2;
        return `M${x} ${y+n(gap-10)}h${8+n(w/2)}l-7 ${1+n(4)}Z`;
      })))));
  };
  const snow = () => r(2,i=>cycle('translate','-56 -155;0 0;94 184',8-i*2,3+i,.21,
    l('#eef8ff',r(110,()=>`M${n(1920)} ${n(1340)-130}l1 2`),i?5:2)));
  const birds = (x,y,count,c=ink) => at(x,y,drift(118,-42,17,r(count,i=>at(i*43,Math.round(Math.abs(i-count/2)*25)+n(19),
    p(c,'M-22-9Q-5-14 0-3Q12-19 24-13Q7-10 1 3Q-11-8-22-9Z'),.45+n(11)/10))));
  const flock = (x,y,c=ink) => at(x,y,cycle('translate','-380 62;295 -51',31,12,.15,
    p(c,'M-45-18Q-16-31 0-6Q20-32 56-26Q19-19 0 5Q-19-17-45-18Z')));
  const skyline = (y,h,c,count=29) => {
    const width=Math.ceil(1920/count);
    let blocks='',shadows='',windows='',beacons='';
    for(let i=0;i<count;i++) {
      const height=60+n(h), x=i*width, w=width+1, top=y-height;
      blocks+='M'+x+' '+y+'V'+top+'h'+w+'V'+y+'Z';
      if(i%3) {
        const mast=n(35)+5;
        blocks+='M'+(x+6)+' '+top+'v-11h12v11ZM'+(x+10)+' '+top+'v-'+mast+'h2v'+mast+'Z';
        if(i%4===1) beacons+='M'+(x+9)+' '+(top-mast)+'h4';
      }
      shadows+='M'+(x+width-9)+' '+top+'v'+height+'h9v-'+height+'Z';
      for(let j=0;j<Math.round(height/22);j++){
        windows+='M'+(x+6+n(Math.max(1,(width-16)/10))*9)+' '+(top+14+13*n((height-23)/13))+'v5';
      }
    }
    return p(c,blocks)+fade(.29,p(dark,shadows))+fade(.48,l(gold,windows,4))+pulse(4.5,l(a,beacons,3));
  };
  const sparks = (x,y,c) => at(x,y,cycle('translate','-17 46;38 -130',3.8,1.4,.29,l(c,r(42,()=> 'M'+(n(230)-115)+' -'+n(190)+'l3 -8'),2)));
  const smoke = (x,y,scale=1) => at(x,y,r(3,i=>cycle('translate','0 0;16 -69;44 -123',6,2*i,.33,fade(.48,l(pale,'M0 0q18-16-3-39t4-46',7)),.4)),scale);
  const fire = (x,y,scale) => at(x,y,d(amber,0,-57,219)+r(3,i=>at(i*44-48,0,
    tween('scale','1 1;1.1 .68;1 1',1.66+i*.39,p(i===1?'#ffba37':'#ff6723','M-28 0C-63-41 10-81-9-141Q70-38 28 0Z')+
      p(paper,'M-10 0Q-37-15 11-74Q32-14 12 0Z')),i===1?1.42:.92)),scale);
  const candle = stamp('candle',box(paper,-6,-35,12,35)+p(gold,'M0-34Q-13-38 0-56Q13-39 0-34')+d(amber,0,-46,39));
  const vigil = (x,y,n) => pulse(3.4,r(n,i=>candle(x+(i-n/2)*38,y+roll(19),.5+roll(8)/10)),.64);
  const banner = (x,y,w,sag,count,item) => {
    const cord = `M0 0Q${w/2} ${sag} ${w} 0`;
    return at(x,y,l(ink,cord,3)+r(count,i=>{
      const t=(i+.5)/count;
      return at(Math.round(w*t),Math.round(2*sag*t*(1-t)),item?item(i):p(i%2?a:b,'M-18 0L0 37 18 0Z'));
    }));
  };
  const lantern = stamp('lamp',p(ink,'M-22 6L-16-24H16L22 6V33H-22ZM-9-25V-38H9V-25Z')+
    box(gold,-13,6,26,20)+l(dark,'M0 6V27',2)+d(amber,0,14,61));
  const ship = p(ink,'M-99-24H93L60 2H-64ZM-7-32V-172Q-57-115-75-32ZM1-32V-145L77-32Z')+
    l(a,'M-7-166V-32H-74M2-142L74-32H2M-81-16H74',3)+glow(-4,-169,19);
  const boat = (x,y,s) => at(x,y,drift(-81,4,15,ship+fade(.48,l(paper,'M-81 10H134M-48 18H59',3))),s);
  const bloom = (c,pistil=gold) => radial(6,p(c,'M0 0Q-13-7-7-18L0-15 6-20Q16-8 0 0Z'))+d(pistil,0,0,5);
  const bough = c => {
    const bud=stamp('bud'+c.slice(1),bloom(c));
    return p(dark,'M1920 12Q1740 212 1520 145L1685 143Q1535 61 1445 73Q1578 42 1720 128Q1810 89 1840 0H1920ZM1908 43Q1840 225 1897 348L1840 260 1798 295 1832 223 1842 98Z')+
      drift(2,6,9,r(45,i=>bud(i<29?1470+n(450):1804+n(116),i<29?73+n(105):120+n(205),.4+n(13)/10)));
  };
  const petals = (color,count=33) => cycle('translate','-162 -241;22 24;104 256',11,5,.3,p(color,r(count,()=>`M${708+n(1164)} ${n(1160)}q8 -14 17 -9q-5 10-17 9`)));
  const meadow = (x,y,w,c,scale=1) => {
    const stem = stamp('stem'+c.slice(1),l('#17583c','M0 0q-28-39 0-94',4)+p('#497f4b','M-10-34Q-51-66-51-30ZM-13-48Q9-87 35-78Z')+at(0,-94,bloom(c)));
    return at(x,y,drift(4,0,7,r(32,()=>stem(n(w),n(90),.55+n(130)/100))),scale);
  };
  const crowd = (x,y,w,count,c) => {
    const coat = stamp('coat'+c.slice(1),d(c,0,-72,11)+p(c,'M-22 0L-16-45Q-15-63 0-63Q19-63 19-40L23 0Z'));
    return r(count,i=>coat(Math.round(x+i*w/count),y+n(14),.37+n(63)/100));
  };
  const wheel = (x,y,scale) => at(x,y,l(ink,'M-83 227L0 0 83 227M-55 155H55',13)+
    spin(42,radial(24,l(ink,'M0 0V-181',4)+l(gold,'M0-165V-185',3)+
    d(a,0,-183,10))+l(ink,'M0-181A181 181 0 0 1 0 181A181 181 0 0 1 0-181Z',9)+
    l(paper,'M0-171A171 171 0 0 1 0 171A171 171 0 0 1 0-171Z',3))+
    d(ink,0,0,25)+glow(0,0,58),scale);
  const burst = (x,y,scale,t,delay,c) => at(x,y,cycle('scale','.05;.95;1.26',t,delay,.35,
    radial(14,l(c,'M0-20Q-26-116 4-161M-9-74Q-4-110-40-142',3)+d(paper,3,-165,5)+d(c,-43,-145,3))+
    d(haze,0,0,116)),scale);
  const train = (x,y,scale,t,dx) => {
    const wheel = stamp('rim',d(dark,0,0,12)+d(gold,0,0,8)+d(ink,0,0,5));
    const car = stamp('car',box('#9c2637',-62,-51,128,42)+box(dark,-68,-59,139,9)+r(6,j=>box(gold,-54+j*19,-43,12,21))+wheel(-41,-9)+wheel(41,-9));
    return at(x,y,cycle('translate','-'+dx+' 0;'+dx+' 0',t,t*.52,.18,r(3,i=>car(-140*(i+1),0))+
      box('#cc332a',-67,-42,131,33)+box('#b31728',-61,-75,46,41)+box(dark,-66,-80,58,8)+box(gold,-51,-65,25,24)+
      box(dark,28,-64,14,28)+box(gold,22,-73,26,10)+r(4,i=>wheel(-52+i*34,-9))+glow(65,-26,52)+smoke(36,-76,.55),1),scale);
  };
  const pagoda = (x,y,s) => at(x,y,p(ink,'M-20 0V-210L0-323 20-210V0Z')+
    r(3,i=>at(0,-i*87,p(ink,'M-101-113Q-51-83 0-148Q51-83 101-113L65-76V0H-65V-76Z')+
      l(a,'M-99-111Q-45-81 0-146Q45-81 99-111',3)+l(gold,'M-38-66V-38M-14-66V-38M14-66V-38M38-66V-38',8),1-i*.17)),s);
  const stone = (x,y,w,h,c) => box(c,x,y,w,h)+fade(.24,l(paper,r(Math.floor(h/22),i=>`M${x} ${y+22*i}h${w}`),2))+
    fade(.22,l(dark,r(Math.floor(h/22),i=>`M${x+12+i%2*26} ${y+22*i}`+'v22m58-22'.repeat(Math.floor(w/58))),3));
  const paint = {brush,shadow,grain,id,a,b,ink,colors,emblem,motif,dark,night,paper,gold,low,mid,pale,n,fade,p,l,e,d,r,box,turn,radial,tween,drift,spin,sway,pulse,colorRamp,stamp,haze,amber,shine,glow,star,sky,moon,stars,mist,ridge,hills,wood,water,snow,birds,flock,skyline,sparks,smoke,fire,candle,vigil,banner,lantern,boat,bloom,bough,petals,meadow,crowd,wheel,burst,train,pagoda,stone,at,mix,cycle,landmark:api.landmark};
  return paint;
};
