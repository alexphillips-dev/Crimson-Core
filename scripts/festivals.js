// Additional calendar art. Delay all path construction until a scene is selected.
// Each row supplies the palette, landscape, emblem and small repeating motif
// shared by the header renderer and the build-time login illustrator.
(() => {
  'use strict';
  const gold = '#ffe8a6', white = '#fff7df';
  // Only the live WebGUI has a server clock. The login SVG is generated
  // offline, so it starts at a fixed New Year's Eve pose on every load.
  const pose = 11*3600 + 55*60 + 15;
  let formatter, zone;
  globalThis.ccClockSeconds = () => {
    const calendar = globalThis.ccHoliday;
    if (!calendar?.now) return pose;
    const now = calendar.now();
    // On a normal server day the hook already supplied both boundaries.
    // Avoid constructing Intl during first paint. Re-resolve after midnight
    // and on days when a timezone transition changes the length of the day.
    const day = globalThis.document?.getElementById('crimson-core-start')?.dataset;
    if (day && calendar.zone === day.zone && day.midnight-day.dayStart === 86400000 &&
        now >= day.dayStart && now < day.midnight) return (now-day.dayStart)%43200000/1000;
    try {
      if (!formatter || zone !== calendar.zone) {
        formatter = new Intl.DateTimeFormat('en-GB', {timeZone:calendar.zone || undefined,
          hourCycle:'h23', hour:'2-digit', minute:'2-digit', second:'2-digit'});
        zone = calendar.zone;
      }
      const parts = Object.fromEntries(formatter.formatToParts(now).map(p => [p.type, Number(p.value)]));
      return (parts.hour%12)*3600 + parts.minute*60 + parts.second + now%1000/1000;
    } catch {
      return pose;
    }
  };
  globalThis.ccClockFace = (login, {a,b,ink,dot:d,line:l,path:p,spin}) => {
    const seconds = login ? pose : globalThis.ccClockSeconds();
    function hand(period, shape) {
      const angle = +(seconds%period*360/period).toFixed(5);
      const motion = login ? '<animateTransform attributeName="transform" type="rotate" values="'+angle+';'+
        (angle+360)+'" dur="'+period+'s" repeatCount="indefinite"/>' : '';
      return '<g class="clock-hand" style="--period:'+period+'" transform="rotate('+angle+')">'+motion+shape+'</g>';
    }
    // The 60-dash chapter ring aligns with four diamonds and eight batons.
    const marks = '<circle r="28.2" fill="none" stroke="'+gold+'" stroke-width="1.6" pathLength="60" stroke-dasharray=".25 .75" stroke-dashoffset=".125"/>'+
      spin(4,p('M0-30 1.8-27 0-23.5-1.8-27Z',white)+
        [30,60].map(n=>'<g transform="rotate('+n+')">'+l('M0-29V-25',a,2)+'</g>').join(''));
    return '<g class="clock-face">'+d(0,0,36,ink)+d(0,0,34,gold)+d(0,0,32,ink)+
      d(0,0,30.8,b)+d(0,0,30,ink)+marks+
      hand(43200,p('M-1.7 1V-13L0-18 1.7-13V1Z',white))+
      hand(3600,p('M-1.15 1V-19L0-24 1.15-19V1Z',a))+
      hand(60,l('M0 6V-25',b,1.3)+d(0,6,1.65,b))+
      d(0,0,2.9,gold)+d(0,0,1.1,white)+'</g>';
  };
  const flame = (p, a) => p('M0 0C-14-7-1-15-3-27C1-24 5-17 4-13L7-16Q12-5 0 0Z',a) +
    p('M0-1Q-5-5 1-14Q6-5 0-1Z',white);
  const petal = (p, c) => p('M0 0Q-13-12 0-29Q13-12 0 0Z',c);
  const gleam = (p,c) => p('M0-10 2-2 8 0 2 2 0 10-2 2-8 0-2-2Z',c);
  const lantern = (p,l,a,b) => p('M-4-8Q-12 0-4 8H4Q12 0 4-8Z',a) +
    p('M0-7Q-5 0 0 7Q5 0 0-7',gold) + l('M-4-8H4M-4 8H4M0 9v4',b,1.4);
  const bloom = (p,d,s,a,b) => s(6,p('M0 1Q-7-11 0-9Q7-11 0 1Z',a)) + d(0,0,3,b);
  const poppy = (p,d,a,ink) => p('M0-6C10-15 14-3 8 0C15 6 4 12 0 7C-5 13-13 4-8 0C-16-6-7-14 0-6Z',a) +
    d(0,0,4,ink) + d(0,0,1.5,gold);
  globalThis.ccFestivals = Object.freeze({
    earthday: ['Earth Day','#49dcca','#8bceff','#071e31','alpine',({a,b,ink,path:p,line:l,dot:d}) => [
      d(0,0,35,b)+d(0,0,33,'#155795')+p('M-24-17L-16-25-4-22-7-18 2-13-8-5-6 1-15-1-20-8ZM-10 1L1 5 7 13-2 16-7 28-10 18-15 11ZM7-25L21-22 29-11 23 1 14-3 12-10 4-14ZM20 12L28 10 22 22 15 20Z',a)+
      l('M-25-12Q-17-13-9-15M-4 21Q10 16 17 16M-24 2Q-4-9 19-7',white,1.8),gleam(p,b)
    ]],
    arborday: ['Arbor Day','#85ea99','#f8cb70','#10271e','garden',({a,b,ink,path:p,dot:d,line:l})=>[
      d(0,-11,25,'#257256')+d(-18,-3,16,a)+d(18,-5,17,'#4bc083')+d(0,-17,17,a)+
      p('M-16 32L-5 28-3 10-19-9-4 1 0-24 5-2 22-14 4 8 6 27 17 32Z',ink)+l('M-16 34H18',b,2),petal(p,a)
    ]],
    holi: ['Holi','#ff73af','#58efe9','#291136','garden',({a,b,path:p,spin:s,at,dot:d})=>[
      s(8,p('M0-7L-5-29 2-34 5-28Z',a))+s(5,d(8,-12,8,b))+d(0,0,10,gold),d(0,0,6,a)+d(6,-5,3,b)+d(-5,-7,2,gold)
    ]],
    mardigras: ['Mardi Gras','#bc91ff','#5cf097','#170c30','city',({a,b,ink,line:l,path:p})=>{
      const lily=p('M0-33Q-14-21-4 4Q-25-26-32-4Q-32 6-21 8Q-22-5-7 7L-15 23-4 16 0 30 5 16 15 23 7 7Q22-5 21 8Q32 6 32-4Q25-26 4 4Q14-21 0-33Z',gold)+l('M-13 8H13',ink,3);
      return [lily,gleam(p,b)];
    }],
    dragonboat: ['Dragon Boat Festival','#ff9566','#64f1ce','#102437','hills',({a,b,ink,path:p,dot:d,line:l})=>[
      p('M-44-6L-32 17H31L36-12 45-22 23-16 24-29 11-12 23-5 18 5H-19Z',a)+l('M-32 11H29M13-9L31-6',gold,2)+d(28,-13,2,ink),p('M-6 1L7-5 3 0 7 6Z',b)
    ]],
    tanabata: ['Tanabata','#75ddfa','#e4a0ff','#0c1641','hills',({a,b,path:p,line:l,at,star})=>[
      l('M-20-19Q9-4 19 19',a,2)+at(-20,-19,1.6,star)+at(19,19,1.5,star),gleam(p,b)
    ]],
    chuseok: ['Chuseok','#fbba69','#94d0f8','#21122b','autumn',({a,b,ink,path:p,line:l,dot:d,leaf})=>[
      d(0,-4,28,gold)+p('M-41 26Q-25 23-19 16L-10 6 0 1 20 9 29 20 43 26Z',ink)+l('M-30 29H36M-13 33H21',b,1.8),leaf
    ]],
    oktoberfest: ['Oktoberfest','#7bd1ff','#ffc259','#0b1c35','city',({a,b,path:p,line:l})=>[
      p('M0-33L34 25H-34Z',a)+p('M0-33L17 25H-17Z',white)+l('M0-33V26M-40 25H40',b,3),p('M0-12L7 0 0 12-7 0Z',a)
    ]],
    onam: ['Onam','#fcb951','#73dfae','#102322','garden',({a,b,path:p,dot:d,spin:s})=>[
      s(12,petal(p,a))+s(8,d(0,-12,5,'#fc6244'))+d(0,0,8,gold),bloom(p,d,s,a,b)
    ]],
    boxing: ['Boxing Day','#ff9e90','#a3f5fc','#192342','snow',({a,b,ink,path:p,line:l})=>[
      p('M-33-19H33V-9H29V33H-29V-9H-33Z',a)+l('M-29-9H29',ink,2)+l('M0 33V-19M-29 11H29',gold,5)+
      l('M0-20C-36-18-21-52 0-20C21-52 36-18 0-20',b,3),gleam(p,b)
    ]],
    epiphany: ['Epiphany','#ffdb70','#b3abff','#1d1640','hills',({a,b,path:p,spin:s,at})=>[
      s(8,p('M-3-3L0-36 3-3Z',a))+at(0,0,1.3,gleam(p,white)),gleam(p,b)
    ]],
    peaceday: ['International Day of Peace','#82e1ea','#bae599','#0d2940','garden',({a,b,path:p,line:l,dot:d})=>[
      p('M-35 7Q-11 12-16-29L0-15 8-30Q6-4 17-10Q23-17 37-4L29-2Q25 16 2 18L-25 30-20 16Z',white)+d(24,-7,1.4,'#1a424f')+l('M34-3L39 16',b,2),petal(p,b)
    ]],
    seollal: ['Seollal','#ff8977','#83cceb','#24142e','snow',({a,b,path:p,line:l,dot:d})=>[
      d(0,0,32,b)+p('M-32 0A32 32 0 0 1 32 0A16 16 0 0 0 0 0A16 16 0 0 1-32 0Z',a),gleam(p,white)
    ]],
    goldenweek: ['Golden Week','#ff9284','#78ebf8','#10213d','alpine',({a,b,ink,path:p,line:l,dot:d})=>[
      p('M-44 0Q-33-25 23-5L43-18 39 0 43 18 23 5Q-33 25-44 0Z',a)+d(-29,0,6,white)+d(-29,0,3,ink)+l('M-17-12V12M22-5V5',gold,2),gleam(p,b)
    ]],
    saints: ['All Saints’ Day','#f6bb83','#cb9cff','#201529','poppies',({a,b,path:p,line:l,at})=>[
      p('M-13-5H13V32H-13Z',white)+at(0,-5,1.14,flame(p,a))+l('M-21 32H21',gold,4),flame(p,b)
    ]],
    family: ['Family Day','#ff9b72','#8de4d9','#261728','snow',({a,b,ink,path:p,line:l})=>[
      p('M-26 25V-8L0-33 26-8V25Z',a)+p('M0 19C-34-3-9-12 0-3C9-12 34-3 0 19Z',ink)+l('M-34-5L0-35 34-5',b,3),gleam(p,a)
    ]],
    anzac: ['Anzac Day','#ff7664','#ffc780','#27141e','poppies',({a,b,ink,path:p,line:l,dot:d,at}) => {
      const flower = poppy(p,d,a,ink);
      return [p('M-31 16H31L22 22H-22ZM-24 26H24V30H-24Z',b) +
        l('M-7 16Q-15 1-14-12M9 16Q17-2 14-7',b,2) +
        at(-14,-12,1.55,flower) + at(14,-7,1.35,flower), flower];
    }],
    bastille: ['Bastille Day','#76beff','#ff6375','#081a35','city',({a,b,ink,path:p,line:l,star}) => [
      p('M-27 32Q-5 8-2-31H2Q5 8 27 32H15Q0 10-15 32Z',white) +
      p('M-4 11L0-8 4 11Z',ink) + l('M-17 15H17M-11 0H11M-5-29H5',a,3) +
      p('M-1-29V-39H15V-31H-1Z',white) + p('M-1-39H4V-31H-1Z',a) + p('M10-39H15V-31H10Z',b), star
    ],true],
    bonfire: ['Bonfire Night','#ff963f','#c487ff','#21112f','hills',({a,ink,path:p,line:l,at,dot:d}) => [
      l('M-26 30L26 18M-26 18L26 30','#bb6337',6) + d(24,29,3,ink) + d(-25,29,3,ink) +
      at(-13,17,1.23,flame(p,'#fc4c32')) + at(11,15,1.55,flame(p,'#fa5830')) +
      at(0,17,2,flame(p,a)) + p('M-15-12l-3-10-3 10zM16-23l-2-8-2 8z',gold), gleam(p,gold)
    ],true],
    carnival: ['Carnival','#48ebdc','#ff65ad','#21104b','city',({a,b,ink,path:p,line:l,at,star}) => {
      const plume = p('M0 0Q-17-22 0-35Q17-22 0 0Z',b) + l('M0 0V-27',ink,1.6);
      return ['<g transform="rotate(-39)">'+plume+'</g><g transform="rotate(39)">'+plume+'</g>' +
        p('M0-5Q-12-23 0-39Q12-23 0-5Z',gold) +
        p('M-37-10Q-11-14 0-3Q11-14 37-10Q30 28 8 16L0 27-8 16Q-30 28-37-10Z',a) +
        p('M-27-3Q-13-6-7 7Q-22 12-27-3ZM27-3Q13-6 7 7Q22 12 27-3Z',ink) + at(0,8,.54,star),
        p('M-8-8L2-4-2 4-10 0Z',b) + p('M5 0h4v9H5Z',gold)];
    }],
    diwali: ['Diwali','#ffb84e','#f36ac8','#2b0e32','city',({a,b,ink,path:p,line:l,at}) => [
      p('M-34 4Q0 14 34 4Q22 33 0 29Q-22 33-34 4Z',a) +
      l('M-23 15Q0 26 23 15',ink,2) + p('M-14 33H14L9 28H-9Z',gold) +
      at(0,5,1.55,flame(p,gold)) + l('M-16-6l-8-4M-13-15l-5-9M16-6l8-4M13-15l5-9',b,2),
      p('M-8 2H8Q0 15-8 2Z',a) + at(0,2,.42,flame(p,gold))
    ]],
    festive: ['Celebration','#60d3ff','#ff6297','#0d1a39','city',({a,b,path:p,line:l,dot:d,spin:s,star,at}) => [
      at(0,-3,1.45,star) + s(12,l('M0-21V-32',a,1.8)+d(0,-36,1.7,b)) +
      s(6,p('M12-14l10-11-6 12Z',white)), star
    ],true],
    harvest: ['Harvest','#ffbf55','#fd7b3a','#24182b','autumn',({a,b,path:p,line:l,repeat,leaf}) => [
      l('M0 33V-29M-5 33Q-5 13-27-6M5 33Q5 13 27-6',a,2.5) +
      p('M0-18Q-9-27 0-37Q9-27 0-18Z',gold) +
      repeat(4,i=>p('M0 '+(i*10-8)+'q-14-2-14-14q14 2 14 14q14-2 14-14q-14 2-14 14',i%2?a:gold)) +
      p('M-7 26Q-34 21-32-4Q-16 0-7 26ZM7 26Q34 21 32-4Q16 0 7 26Z',b), leaf
    ]],
    heritage: ['Heritage','#53d3c0','#f9c16d','#0d2430','hills',({a,b,ink,path:p,line:l,repeat}) => [
      p('M-35-8L0-30 35-8ZM-30 24H30V29H-30ZM-36 31H36V34H-36Z',a) +
      l('M-32-5H32',b,3) + repeat(5,i=>p('M'+(i*12-27)+' -2h6v24h-6Z',white)) +
      p('M-10-14L0-21 10-14Z',ink), gleam(p,b)
    ]],
    kingsday: ['King’s Day','#ff933e','#5cb8ff','#122046','city',({a,b,ink,path:p,line:l,dot:d,at,star}) => {
      const crown = p('M-35-16-17-4 0-25 17-4 35-16 26 16H-26Z',a)+
        l('M-26 22H26',gold,4)+d(0,-30,4,gold)+d(-35,-20,3,b)+d(35,-20,3,b)+d(0,3,10,ink)+at(0,3,.75,star);
      return [crown,at(0,0,.28,crown)];
    }],
    lanterns: ['Lantern festival','#ff886d','#ffd663','#23143e','hills',({a,b,path:p,line:l,at}) => {
      const lamp = lantern(p,l,a,b);
      return [l('M0-38V-24M-25-15V-3M25-15V-3',b,1.5)+at(0,-3,2.6,lamp)+at(-25,8,1.35,lamp)+at(25,8,1.35,lamp),lamp];
    }],
    lights: ['Starlight','#d99eff','#85edff','#171238','alpine',({a,b,path:p,line:l,spin:s,at}) => [
      s(8,petal(p,a)) + s(8,l('M0-8V-26',b,1.6)) + at(0,0,1.8,gleam(p,white)), gleam(p,b)
    ]],
    lunar: ['Lunar New Year','#ff6856','#ffcc55','#280c23','hills',({a,b,path:p,line:l,at,dot:d}) => {
      const lamp = lantern(p,l,a,b);
      return [at(0,-6,3.17,lamp) + d(0,-6,11,a) + p('M0-14L8-6 0 2-8-6Z',gold) +
        l('M-7 21V31M7 21V31M0 21V36',a,2),lamp];
    }],
    matariki: ['Matariki','#8fe7ff','#a59aff','#081b3b','alpine',({a,b,path:p,at,dot:d}) => [
      [[-30,-12,.51],[-18,2,.81],[-13,18,.5],[-6,-15,1.1],[0,1,.62],[13,-4,.78],[15,17,1.2],[24,6,.6],[29,-9,.56]]
        .map(([x,y,k],i)=>at(x,y,k,d(0,0,3,i%2?b:a)+gleam(p,white))).join('')+
        p('M-34 31L-13 21 2 31 10 27 15 32 26 21 37 31Z',a),gleam(p,white)
    ]],
    midautumn: ['Mid-Autumn Festival','#ffcd7c','#f89c78','#171434','autumn',({a,b,ink,path:p,line:l,at,dot:d}) => [
      d(0,-4,30,gold)+d(9,-17,5,'#f8c56c')+d(17,-11,2,'#f8c56c')+
      p('M-34 16Q-20 11-10 18C-14 6-6 0 0 0C-12-16-5-28 1-5C3-28 14-24 6-1Q17 5 12 13Q16 26 5 29H-9Q-24 27-34 16Z',ink)+
      d(6,6,1.6,white) + l('M-33 23H-18M14 21H36M-17 33H20',a,2), lantern(p,l,b,a)
    ]],
    midsummer: ['Midsummer','#ffd464','#70dcbe','#0f2932','garden',({a,b,ink,path:p,line:l,dot:d,at,spin:s}) => {
      const flower = bloom(p,d,s,b,a);
      return [d(0,-5,19,a)+s(12,l('M0-26V-34',gold,2))+
        p('M-35 6Q-24 23-4 11Q23 0 35 13V33H-35Z',ink) +
        l('M-30 12Q0 40 30 12',b,1.6)+at(-21,18,1,flower)+at(21,18,1,flower)+at(0,24,1.1,flower),flower];
    }],
    muertos: ['Día de los Muertos','#ff9254','#ff59aa','#2a0e35','garden',({a,b,ink,path:p,line:l,dot:d,at,spin:s}) => {
      const marigold = bloom(p,d,s,a,gold);
      return [p('M-18 29V16C-37 7-28-28 0-28S37 7 18 16V29Q0 35-18 29Z',white) +
        d(-11,1,8,ink)+d(11,1,8,ink)+d(-11,1,4,b)+d(11,1,4,b)+
        p('M0 6L5 16H-5Z',ink)+l('M-14 23H14M-9 19V27M0 19V28M9 19V27',ink,2)+
        at(-18,-20,1.24,marigold)+at(18,-20,1.24,marigold)+at(0,-25,1.42,marigold),marigold];
    }],
    remember: ['Remembrance','#f57f83','#ffdaa4','#1d1729','poppies',({a,b,ink,path:p,line:l,dot:d,at}) => [
      l('M0 28V37',b,2)+p('M-14-1H14V31H-14Z',white)+p('M-14-1L-7 2-4 10-1 4 4 5 10-1Z',a)+
      at(0,-2,1.23,flame(p,b))+l('M-20 32H20',a,3),poppy(p,d,a,ink)
    ]],
    spring: ['Spring blossom','#ffa5cd','#98f3c2','#221634','garden',({a,b,ink,path:p,line:l,dot:d,at,spin:s}) => [
      s(5,petal(p,a)+l('M0-11V-22',ink,1.5)) + d(0,0,10,b) + d(0,0,6,gold),at(0,0,.9,bloom(p,d,s,a,b))
    ]],
    winter: ['Winter sky','#80ceff','#cec0ff','#102040','snow',({a,b,path:p,line:l,dot:d,at,spin:s}) => {
      const ice = s(6,l('M0 0V-34M-8-25 0-18 8-25M-5-31 0-26 5-31',a,2.5)+d(0,-35,2,b));
      return [ice+d(0,0,6,white),at(0,0,.26,ice)];
    }]
  });
})();
