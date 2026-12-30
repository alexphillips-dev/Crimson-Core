// Original vector panoramas. Only the current date's artwork is constructed.
// Each row defines the UI accent, sky light, night ink and landscape.
function holidayParts(id) {
  const regional = globalThis.ccFestivals?.[id];
  const [name, a, b, ink, land] = regional || {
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
    canada: ['Canada Day', '#ff5965', '#fffbe2', '#27091d', 'alpine'],
    australia: ['Australia Day', '#ffd54e', '#62e8b7', '#08251e', 'mesa'],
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
  const fireworks = regional?.[6] || ['newyear','fourth','countdown','canada','australia'].includes(id);
  const blaze = spin(12,path('M-5-20 0-31 5-20Z', '#fff4dc')) + dot(0,0,21,'#fff4dc') +
    dot(0,0,19,ink) + at(0,0,1.53,star);
  const tent = path('M-42 24-9-21 24-21 45 24Z',ink) + path('M-9-19-2 23H-38Z',b) +
    path('M-10-7-9 23H-29Z',ink) + line('M-42 24-9-21 24-21 45 24M-9-21 10 24',a,2);
  const [center, side] = regional?.[5]({a,b,ink,at,path,line,dot,star,leaf,spin,repeat}) || [];
  const emblem = center || {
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
    canada: at(0,0,3.4,leaf)+line('M0 29V-18M0 10-16-2M0 10 16-2',ink,1.6),
    australia: at(-10,-22,1.25,star)+at(-10,24,1.5,star)+at(14,-5,1.1,star)+at(-32,-8,1,star)+at(0,6,.52,star),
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
  const motif = side || {
    canada:leaf, valentine:heart, patrick:clover, easter:egg, mothers:flower, thanksgiving:leaf, halloween:bat,
    memorial:flower, christmas:star, veterans:star, labor:star, fathers:pine, joint:star
  }[id] || star;
  return {name, colors, emblem, motif, a, b, ink, land, fireworks, star, heart, flower, leaf, clover,
    pine, egg, bat, cabin, medal, tent, blaze, repeat, path, line, dot, at, spin};
}

function holidayArt(id) {
  const parts = holidayParts(id);
  const svg = globalThis.ccPanorama(id, parts);
  return {name:parts.name, colors:parts.colors, svg};
}
