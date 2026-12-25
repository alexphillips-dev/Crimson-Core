// This inline script runs before any theme CSS. Only the resolved appearance
// reaches the document. The saved choices stay on the script for midnight.
(() => {
  'use strict';
  // Shared by installed pages and the standalone preview. Color math uses sRGB.
function rgb(hex) {
  return [1, 3, 5].map(i => parseInt(hex.slice(i, i + 2), 16));
}
function mixHex(a, b, fraction) {
  const end = rgb(b);
  return '#' + rgb(a).map((v, i) => Math.round(v + (end[i] - v) * fraction)
    .toString(16).padStart(2, '0')).join('');
}
// The initial paint and midnight timer use the same server calendar and illustration.
function holidayOn(year, month, day) {
  const weekday = new Date(Date.UTC(year, month - 1, day)).getUTCDay();
  const week = Math.ceil(day / 7);
  const fixed = {
    101: 'newyear', 214: 'valentine', 317: 'patrick', 619: 'juneteenth', 704: 'fourth',
    1031: 'halloween', 1111: 'veterans', 1224: 'eve', 1225: 'christmas', 1231: 'countdown'
  };
  if (weekday === 1) {
    if (month === 1 && week === 3) return 'king';
    if (month === 2 && week === 3) return 'presidents';
    if (month === 5 && day >= 25) return 'memorial';
    if (month === 9 && week === 1) return 'labor';
    if (month === 10 && week === 2) return 'october';
  }
  if (month === 11 && weekday === 4 && week === 4) return 'thanksgiving';
  if (weekday === 0) {
    if (month === 5 && week === 2) return 'mothers';
    if (month === 6 && week === 3) return day === 19 ? 'joint' : 'fathers';
    // Gregorian Easter (Meeus/Jones/Butcher). All arithmetic is calendar-only.
    if (month === 3 || month === 4) {
      const floor = Math.floor;
      const a = year % 19, b = floor(year / 100), c = year % 100;
      const g = floor((b - floor((b + 8) / 25) + 1) / 3);
      const h = (19*a + b - floor(b/4) - g + 15) % 30;
      const l = (32 + 2*(b % 4) + 2*floor(c/4) - h - c % 4) % 7;
      const date = h + l - 7*floor((a + 11*h + 22*l)/451) + 114;
      if (month === floor(date / 31) && day === date % 31 + 1) return 'easter';
    }
  }
  return fixed[month * 100 + day] || null;
}

function calendarFormat(zone) {
  return new Intl.DateTimeFormat('en-US', {
    timeZone: zone, year: 'numeric', month: 'numeric', day: 'numeric'
  });
}

function holidayAt(formatter, now) {
  const parts = Object.fromEntries(formatter.formatToParts(now).map(p => [p.type, Number(p.value)]));
  return holidayOn(parts.year, parts.month, parts.day);
}

function installHoliday(key, theme) {
  const existing = document.getElementById('crimson-core-season');
  if (existing?.dataset.key === key) return existing;
  existing?.remove();
  // Use the very same composition as a still image for reduced motion.
  const image = svg => 'url("data:image/svg+xml,' + encodeURIComponent(svg) + '")';
  const title = "<svg xmlns=\"http://www.w3.org/2000/svg\" viewBox=\"0 0 340 46\" fill=\"#f6e5df\" fill-rule=\"evenodd\">\n  <title>Crimson Core</title>\n  <defs>\n    <path id=\"c\" d=\"M0 5 5 0h15l5 5v10h-9V8H9v26h7v-7h9v10l-5 5H5l-5-5Z\"/>\n    <path id=\"r\" d=\"M0 42V0h20l5 5v16l-5 5 6 16h-9l-5-15H9v15ZM9 19h7V8H9Z\"/>\n    <path id=\"o\" d=\"M0 5 5 0h16l5 5v32l-5 5H5l-5-5ZM9 8v26h8V8Z\"/>\n  </defs>\n  <g transform=\"translate(2 2)\">\n    <use href=\"#c\"/>\n    <use href=\"#r\" x=\"30\"/>\n    <path transform=\"translate(61)\" d=\"M0 0h9v42H0Z\"/>\n    <path transform=\"translate(75)\" d=\"M0 42V0h10l6 19 6-19h10v42h-8V17l-6 17h-4L8 17v25Z\"/>\n    <path transform=\"translate(112)\" d=\"M0 5 5 0h15l5 5v8h-9V8H9v8h11l5 5v16l-5 5H5l-5-5v-9h9v6h7v-9H5l-5-5Z\"/>\n    <use href=\"#o\" x=\"142\"/>\n    <path transform=\"translate(173)\" d=\"M0 42V0h9l10 23V0h8v42h-9L8 19v23Z\"/>\n    <g fill=\"#ff343e\" transform=\"translate(221)\">\n      <use href=\"#c\"/>\n      <use href=\"#o\" x=\"30\"/>\n      <use href=\"#r\" x=\"61\"/>\n      <path transform=\"translate(92)\" d=\"M0 0h23v8H9v8h11v9H9v9h14v8H0Z\"/>\n    </g>\n  </g>\n  <path d=\"M1 14H339M5 33H338\" stroke=\"#050304\" opacity=\".22\"/>\n</svg>\n";
  const style = document.createElement('style');
  style.id = 'crimson-core-season';
  style.dataset.key = key;
  const tokens = Object.entries(theme.colors).map(([name, value]) =>
    '--crimson-core-' + name + ':' + value + ';').join('');
  // The panel can be parsed before its deferred preview handler runs.
  const match = '[data-crimson-core="' + key + '"]';
  const selector = ':is(html' + match + ',html' + match + ' :is(#crimson-core-settings,#crimson-core-sample),' +
    ':is(#crimson-core-settings,#crimson-core-sample)' + match + ')';
  style.textContent = selector + '{' + tokens + '--crimson-core-art:none;--crimson-core-panorama:' +
    image(theme.svg) + ';}' + selector + '[data-crimson-core-wordmark]{--crimson-core-title:' +
    image(title.replace('#ff343e', theme.colors.accent)) + ';}';
  document.head.append(style);
  return style;
}

// Original vector panoramas. Only the current date's artwork is constructed.
// Each row defines the UI accent, sky light, night ink and landscape.
function holidayArt(id) {
  const [name, a, b, ink, land] = {
    newyear: ['New Year’s Day', '#ffd075', '#82e6ff', '#0b1028', 'city'],
    king: ['Martin Luther King Jr. Day', '#f4b662', '#e4d2ff', '#211335', 'hills'],
    valentine: ['Valentine’s Day', '#ff598c', '#ffbaaa', '#28081e', 'garden'],
    presidents: ['Presidents’ Day', '#95b7ff', '#ff7768', '#081431', 'city'],
    patrick: ['St. Patrick’s Day', '#54e477', '#ffd65a', '#042216', 'hills'],
    easter: ['Easter', '#c998ff', '#ffda86', '#201436', 'garden'],
    mothers: ['Mother’s Day', '#ffa3bd', '#9df4ce', '#32122b', 'garden'],
    memorial: ['Memorial Day', '#ff6861', '#ffcc90', '#190e1a', 'poppies'],
    fathers: ['Father’s Day', '#66c8ff', '#ffac59', '#0a1b2b', 'alpine'],
    juneteenth: ['Juneteenth', '#ff6364', '#a8daff', '#101b40', 'hills'],
    joint: ['Juneteenth and Father’s Day', '#ff9175', '#b7e4ff', '#121d37', 'alpine'],
    fourth: ['Independence Day', '#71a5ff', '#ff4656', '#080e2b', 'city'],
    labor: ['Labor Day', '#ffa447', '#73ebde', '#10232c', 'works'],
    october: ['Indigenous Peoples’ Day', '#54dfc2', '#ff9d56', '#0a1c27', 'mesa'],
    halloween: ['Halloween', '#ff8829', '#ad63ff', '#1c0a2d', 'spooky'],
    veterans: ['Veterans Day', '#eabc6c', '#84b2fa', '#0b1b34', 'alpine'],
    thanksgiving: ['Thanksgiving', '#ff9848', '#ffe190', '#2e1010', 'autumn'],
    eve: ['Christmas Eve', '#81deff', '#ac82ff', '#0b1536', 'snow'],
    christmas: ['Christmas Day', '#55e195', '#ff475d', '#041f1c', 'snow'],
    countdown: ['New Year’s Eve', '#ffcd55', '#da87ff', '#1c0c33', 'city']
  }[id];
  const mix = (x, y, pct) => mixHex(y, x, pct / 100);
  const colors = {
    bg: mix(ink,'#000000',52), panel: ink, raised: mix(a,ink,12),
    line: mix(a,ink,21), border: mix(a,ink,38), hover: mix(a,ink,19),
    accent: a, soft: mix(a,'#ffffff',65), text: mix(a,'#ffffff',11), muted: mix(a,'#c7c9d2',23)
  };
  const repeat = (n, fn) => Array.from({length:n}, (_, i) => fn(i)).join('');
  const at = (x,y,s,body) => `<g transform="translate(${x} ${y}) scale(${s})">${body}</g>`;
  const path = (d,fill) => `<path fill="${fill}" d="${d}"/>`;
  const line = (d,color,width=1) => `<path d="${d}" stroke="${color}" stroke-width="${width}" fill="none"/>`;
  const dot = (x,y,r,fill) => `<circle cx="${x}" cy="${y}" r="${r}" fill="${fill}"/>`;
  const spin = (n,shape) => repeat(n,i => `<g transform="rotate(${i*360/n})">${shape}</g>`);
  const star = path('M0-10 2-3 10-3 4 1 6 9 0 4-6 9-4 1-10-3-2-3Z','#fff8cb');
  const heart = path('M0 9C-24-7-5-14 0-5C5-14 24-7 0 9Z',a);
  const leaf = path('M0 10-1 4-9 1-6-1-8-6-3-4 0-11 3-4 8-6 6-1 9 1 1 4Z',a);
  const flower = spin(7,dot(0,-6,4,a)) + dot(0,0,4,b) + dot(0,0,2,ink);
  const clover = spin(3,at(0,-8,.85,heart)) + line('M0 0Q-5 8 1 16',a,2);
  const pine = path('M0-48 9-29 5-30 14-18 9-19 20-4 3-6 3 0H-3V-6L-20-4-9-19-14-18-5-30-9-29Z',ink);
  const egg = path('M0-14C9-14 19 12 0 12S-9-14 0-14Z',b) +
    path('M-9-5-4-1 0-5 5-1 9-5 10-1 5 3 0-1-4 3-10-1Z',a) + line('M-9 6H9',ink,2);
  const bat = path('M0-1-3-4-3-1Q-10-9-19-6Q-13-4-14 1Q-7-3-6 3Q-2 1 0 7Q2 1 6 3Q7-3 14 1Q13-4 19-6Q10-9 3-1V-4Z',ink);
  const cabin = path('M-23 0v-22L0-39l23 17V0ZM9-27v-10h6v16Z',ink) +
    line('M-27-20 0-40 27-20','#e2f7ff',3) + path('M-15-16h7v9h-7zm23 0h7v9H8zM-3 0v-15h6V0', '#ffbe61');
  const medal = path('M-24-32H-5L9-7-1 6ZM5-32H24L1 6-10-7Z',b) +
    dot(0,10,24,ink) + dot(0,10,21,a) + dot(0,10,18,ink) + at(0,10,1.5,star);
  const fireworks = ['newyear','fourth','countdown'].includes(id);
  const burst = spin(18, path('M-1-11 0-38 1-11Z',a)+dot(0,-41,1.3,'#fff6cd'));
  const blaze = spin(12,path('M-5-20 0-31 5-20Z', '#fff4dc')) + dot(0,0,21,'#fff4dc') +
    dot(0,0,19,ink) + at(0,0,1.53,star);
  const tent = path('M-42 24-9-21 24-21 45 24Z',ink) + path('M-9-19-2 23H-38Z',b) +
    path('M-10-7-9 23H-29Z',ink) + line('M-42 24-9-21 24-21 45 24M-9-21 10 24',a,2);
  const cities = repeat(19,i=>{
    const h = 14 + (i*23 % 31);
    return at(i*19,0,1,path(`M0 0V-${h}h18V0Z`,ink) +
      path(`M7-${h}v-6h3v6Z`,ink) +
      repeat(3,j=>path(`M${3+j*5} -${h-3}h2v2h-2Z`,j===i%3 ? b : a)));
  });
  const winter = land==='snow';
  const village = repeat(10,i=>at(i*36,0,.52+(i*7%9)*.12,
    i===4 && winter ? cabin : pine + (winter ? line('M-9-29 0-46 9-29M-14-18-6-28M6-28 14-18','#acdffc',1.7) : '')));
  const ridge = path('M-5 0V-17L36-46 65-24 120-55 166-24 207-30 251-16 310-49 366-17V0Z',ink);
  const factory = path('M0 0V-30l34 13v-13l36 15v-26h10v23h14v-48h8v50h18v-26l38 20v-20l38 20h33v-35h11v35h31v-17l48 20v-20l41 22V0Z',ink) +
    path('M9-12h49v3H9ZM137-15h44v3h-44ZM270-10h38v3h-38Z',b) + dot(98,-66,2,a);
  const woods = repeat(9,i=>at(20+i*40,0,.55+(i*17%11)*.07,
    line('M0 0V-25M0-8-13-24M0-12 11-27',ink,4) +
    (land==='spooky' ? line('M-13-24-11-35M-13-24-23-26M10-26 20-31M11-27 8-39M0-25-4-40',ink,2) :
      dot(0,-34,19,ink)+dot(-13,-26,11,ink)+dot(11,-26,13,ink))));
  const scenery = {
    city: cities, works: factory, alpine: village, snow: village, spooky: woods, autumn: woods,
    mesa: path('M0 0V-9L42-15 51-49 83-49 88-22 115-23 121-61 129-61 142-17 177-10 231-8 245-31 282-32 290-21 337-21 360-9V0Z',ink),
    garden: repeat(13,i=>at(i*28,0,.5+(i%3)*.2,line('M0 0Q7-20 0-33',ink,3)+at(0,-33,1,flower))),
    poppies: repeat(11,i=>at(i*33,0,.44+(i%4)*.24,line('M0 0V-28',ink,2)+at(0,-28,1,flower))),
    hills: ridge
  }[land];
  const emblem = {
    newyear: spin(16,line('M0-24V-35',a,2)) + at(0,0,2.1,star) +
      line('M-26 28H26M-17 33H17M-7 38H7',b,2),
    king: path('M-45 6Q-22 6-15 0Q-29-10-29-33L-17-21-18-32 0-11Q14-3 19-10Q23-18 31-13L38-10 31-7Q20-4 17 6Q4 23-16 12L-41 26-36 15Z','#fff4dc') +
      line('M30-8Q42-6 46-20',ink,1.6)+path('M38-9Q36-22 44-17ZM43-12Q57-19 49-11Z',ink)+dot(26,-11,1.2,ink),
    valentine: at(0,2,3.72,heart)+at(0,2,2.98,path('M0 9C-24-7-5-14 0-5C5-14 24-7 0 9Z',ink))+at(0,1,1.5,heart),
    presidents: path('M-51 27H51V33H-51ZM-46-5H46V0H-46ZM-49-8-18-15Q-16-29-2-30V-35H2V-30Q16-29 18-15L49-8Z',ink) +
      repeat(11,i=>path(`M${-43+i*8} 0h5v28h-5Z`,ink))+at(0,-18,.6,star),
    patrick: at(0,-4,2.02,clover)+line('M0-4V-20M0-4 16 4M0-4-16 4',ink,2),
    easter: at(-26,10,1.55,egg)+at(26,10,1.55,egg)+
      path('M-11-7C-29-46-8-48-3-9H3C6-48 28-47 11-7Q25 7 11 15Q25 36 0 34Q-25 36-11 15Q-25 7-11-7Z',ink)+dot(-6,3,1.4,a)+dot(6,3,1.4,a),
    mothers: at(-24,5,1.76,flower)+at(24,5,1.76,flower)+at(0,-8,2.5,flower)+at(0,-8,.69,heart),
    memorial: path('M-33 32H33V26H22V21H12V7H-12V21H-22V26H-33Z',ink)+
      path('M0 6C-27-4-3-19-6-36C21-16 15-1 0 6Z',a)+path('M0 6Q-9-2 2-16Q10 2 0 6Z','#fff6cf'),
    fathers: tent+at(24,-28,.65,star),
    juneteenth: blaze,
    joint: at(-28,4,.84,tent)+at(28,-6,.92,blaze),
    fourth: at(0,0,3.6,star)+at(0,0,2.75,path('M0-10 2-3 10-3 4 1 6 9 0 4-6 9-4 1-10-3-2-3Z',b))+at(0,0,1.84,star),
    labor: `<g class="spin">${spin(12,path('M-5-35H5V-22H-5Z',ink))}${dot(0,0,27,ink)}${dot(0,0,21,a)}${dot(0,0,18,ink)}</g>`+
      path('M-15-8-4-14H12V-6H2V14H-4V-6Z',b),
    october: dot(0,0,30,ink)+dot(0,0,27,b)+path('M-52 18-23-9-13 4 2-22 25 7 35-4 52 22Z',ink)+
      path('M-7-6 2-22 14-6 4-11 1-7-2-11Z',a)+line('M-38 25H38M-13 30H21',a,2),
    halloween: path('M-6-20-4-32 8-36 12-30 3-28 4-19Z',ink)+dot(-15,4,25,a)+dot(15,4,25,a)+dot(0,4,28,a)+
      path('M-28-9-8-2-22 3ZM28-9 8-2 22 3ZM0-2-5 6H5ZM-26 8-14 13-11 9-5 14 7 14 11 10 15 13 26 8 16 21 3 23 3 19-4 19-4 23-17 20Z',ink),
    veterans: medal,
    thanksgiving: at(-30,8,1.6,leaf)+at(30,8,1.6,leaf)+path('M-3-8-9-25 1-34 6-31 0-21 5-7Z',ink)+
      repeat(5,i=>dot(i*10-20,8,18,i%2 ? a : b))+line('M-6-10Q-14 6-6 26M6-10Q14 6 6 26',ink,1.8),
    eve: at(-18,28,1.25,cabin)+at(14,29,1,pine)+at(22,-22,1.17,star),
    christmas: at(0,35,1.5,pine)+at(0,-33,.83,star)+line('M-10-5Q4 3 13-4M-19 12Q0 21 19 12','#ffdf84',2)+
      [-13,0,12,-5,8].map((x,i)=>dot(x,[12,-13,12,4,1][i],2.6,i%2 ? '#ffce68':b)).join(''),
    countdown: dot(0,0,35,ink)+dot(0,0,32,a)+dot(0,0,30,ink)+spin(12,line('M0-24V-29',a,2))+
      line('M-9-18 0 0V-23','#fff6ca',3)+dot(0,0,3,b)
  }[id];
  const motif = {
    valentine:heart, patrick:clover, easter:egg, mothers:flower, thanksgiving:leaf, halloween:bat,
    memorial:flower, christmas:star, veterans:star, labor:star, fathers:pine, joint:star
  }[id] || star;
  const far = repeat(6,i=>at(-360*i,0,1,ridge));
  const lights = repeat(12,i=>dot(15+i*30,6+i*37%47,i%3===0?1:.52,'#fff8e1'));
  const stars = repeat(6,i=>at(i*60+14,15+(i*19%37),.16+i%3*.11,star));
  const skyline = `<g id="bank">${scenery}${path('M0 0H361V19H0Z',ink)}</g>`;
  const decorations = repeat(4,i=>at(i*88+28,22+(i*19%41),fireworks ? .65+(i%2)*.35 : .5+(i%3)*.24,
    fireworks ? `<g class="burst" style="--time:${6+i}s;--offset:-${i*2+2}s">${burst}</g>` : motif));
  const river = repeat(11,i=>{
    const width = 156 - i*10;
    const gap = 8 + i*19%34;
    return line(`M${-width+i*7%23} ${79+i*2}H-${gap}M${gap/2} ${79+i*2}H${width-i*11%19}`,i%2 ? a : b,1);
  });
  const snowflake = spin(6,line('M0 0V-7M-2-5 0-3 2-5','#f5fcff',.95));
  const flecks = repeat(32,i=>at((i*137)%362,i*37%100,.28+(i%5)*.08,
    winter && i%4===0 ? snowflake : land==='autumn' && i%5===0 ? leaf : dot(0,0,2,'#fffbd3')));
  const particles = repeat(2,i=>`<g class="${winter || land==='autumn' ? 'fall' : 'float'}" style="--time:${14+i*7}s;--offset:-${i*11+3}s"><rect x="-3000" y="-110" width="6000" height="320" fill="url(#flecks)"/></g>`);
  const svg = `<svg xmlns="http://www.w3.org/2000/svg" class="wide" width="100%" height="100%" viewBox="-345 0 690 100">
    <title>Crimson Core / ${name}</title>
    <defs>
      <linearGradient id="sky" x2="0" y2="1">
        <stop stop-color="${ink}"/><stop offset=".47" stop-color="${ink}"/>
        <stop offset=".77" stop-color="${b}"/><stop offset="1" stop-color="${ink}"/>
      </linearGradient>
      <radialGradient id="light"><stop stop-color="${a}"/><stop offset="1" stop-color="${a}" stop-opacity="0"/></radialGradient>
      <radialGradient id="halo"><stop stop-color="${b}"/><stop offset="1" stop-color="${b}" stop-opacity="0"/></radialGradient>
      <pattern id="stars" patternUnits="userSpaceOnUse" width="360" height="100">${lights}${stars}</pattern>
      <pattern id="flecks" patternUnits="userSpaceOnUse" width="360" height="100">${flecks}</pattern>
      ${skyline}
      <linearGradient id="banks" gradientUnits="userSpaceOnUse" x1="-210" x2="210">
        <stop stop-color="white"/><stop offset=".35" stop-color="black"/><stop offset=".65" stop-color="black"/><stop offset="1" stop-color="white"/>
      </linearGradient>
      <mask id="valley" maskUnits="userSpaceOnUse" x="-3000" y="0" width="6000" height="100">
        <path fill="url(#banks)" d="M-3000 0H3000V100H-3000Z"/>
      </mask>
      <pattern id="terrain" width="360" height="100" patternUnits="userSpaceOnUse">
        <g transform="translate(0 80)"><use href="#bank"/></g>
      </pattern>
      <g id="details">${decorations}</g>
      <g id="back">${far}</g>
    </defs>
    <path fill="url(#sky)" d="M-3000 0H3000V100H-3000Z"/>
    <ellipse fill="url(#light)" cy="73" rx="1150" ry="82" opacity=".66"/>
    <path fill="url(#stars)" class="pulse" d="M-3000 0H3000V60H-3000Z"/>
    <g class="drift" opacity=".24">${path('M-1530 30l300-7 407 8-280 4ZM-894 51l323-6 210 6-378 3ZM-362 24l213-5 143 5-170 4ZM46 32l311-6 245 6-232 4ZM450 20l300-6 369 6-400 3Z',a)}</g>
    <g opacity=".46" transform="translate(0 75)"><use href="#back"/><use href="#back" transform="scale(-1 1)"/></g>
    <path mask="url(#valley)" fill="url(#terrain)" d="M-3000 0H3000V100H-3000Z"/>
    ${path('M-3000 76H-169L-59 82-145 91H-3000ZM3000 76H169L59 82 145 91H3000Z',ink)}
    <ellipse class="pulse" cx="0" cy="48" rx="168" ry="76" fill="url(#halo)"/>
    <path d="M-3000 78H3000V100H-3000Z" fill="${ink}"/>
    <ellipse cy="78" rx="572" ry="13" fill="url(#light)" opacity=".36"/>
    <g opacity=".5"><g class="ripples">${river}</g></g>
    ${repeat(8,i=>at((i%2===0?1:-1)*(108+Math.floor(i/2)*360),i%2===0 ? 0 : -8,1,'<use href="#details"/>'))}
    <g transform="translate(0 45)">
      ${['countdown','fourth','labor','valentine','newyear','juneteenth','veterans'].includes(id) ? `
      ${dot(0,0,38,ink)}
      <circle r="39" fill="none" stroke="${a}" opacity=".7"/>
      <circle class="charge" style="--time:32s;--length:-96" r="42" fill="none" stroke-dasharray="16 3 2 3" stroke="${b}"/>
      ${dot(0,0,38,'url(#light)')}` :
      `<ellipse fill="url(#light)" rx="102" ry="62"/>
      <circle r="35" fill="${ink}" fill-opacity=".73" stroke="${b}" stroke-opacity=".56"/>`}
      ${emblem}
    </g>
    <g display="none" class="fx particles">${particles}</g>
  </svg>`;
  return {name, colors, svg};
}

  const start = document.currentScript;
  const {clock, zone, config} = start.dataset;
  const appearance = JSON.parse(config);
  start.dataset.started = Date.now();
  try {
    const id = holidayAt(calendarFormat(zone), Number(clock));
    if (id) {
      const key = 'holiday-' + id;
      installHoliday(key, holidayArt(id));
      appearance.crimsonCore = appearance.crimsonCoreArt = key;
    }
  } catch (error) {
    // A browser without the server's timezone can still show the saved theme.
    if (!(error instanceof RangeError)) throw error;
  } finally {
    Object.assign(document.documentElement.dataset, appearance);
  }
})();
