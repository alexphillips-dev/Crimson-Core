// Silhouette coordinates share a baseline at the origin. Compound paths keep
// the repeated architectural details cheap on the login and WebGUI headers.
function landmark(id, a, b, ink) {
  const gold = '#ffd777', ivory = '#fff0cb', lamp = '#ff9035';
  const path = (d, color = ink, alpha = 1, width = 0) =>
    '<path ' + (width ? 'fill="none" stroke="' + color + '" stroke-width="' + width : 'fill="' + color) +
    (alpha === 1 ? '' : '" opacity="' + alpha) + '" d="' + d + '"/>';
  const line = (d, c = gold, w = .7, opacity = 1) => path(d, c, opacity, w);
  const both = s => s + '<g transform="scale(-1 1)">' + s + '</g>';
  const repeat = (n, draw) => Array.from({length:n}, (_,i) => draw(i)).join('');
  const panes = (x,y,n,step,w=2,h=4) => repeat(n,i => 'M'+(x+step*i)+' '+y+'v'+h+'h'+w+'v-'+h+'z');
  const round = (x,y,r,c) => '<circle cx="'+x+'" cy="'+y+'" r="'+r+'" fill="'+c+'"/>';
  let s;
  switch (id) {
    case 'paris':
      s = path('M-76 0v-19h4l4-9h6v-5h3v5h4l4 9v7h3v-10l8-6 8 6v8h5v-5h6v19M25 0v-17h5l4-8h4v-6h3v6h6l5 8v4h4v-10l6-6 8 7v6h6V0') +
        path(panes(-71,-17,5,4)+panes(-46,-20,3,5)+panes(32,-15,4,5)+panes(59,-21,3,4),gold,.85) +
        line('M-76-19h25m3-3 8-6 8 6M30-17h22m4-6 6-6 8 7',b) +
        both(path('M11 0Q10-10 0-10v-3h12Q4-24 2-53H0v-4h3Q5-21 21 0h-6l-3-10 1 10') +
          line('M0-55H3Q6-22 21 0M6-27l-3 4 5 4-3 4 6 2M12-12l4 4-3 3 5 4M5-29 0-35l3-5-3-6 2-5',gold,.65)) +
        path('M-15-14h30v3h-30zM-9-26H9v3H-9zM-4-56h8v3h-8zM-1-56v-6h2v6') +
        line('M-15-14h30M-9-26H9M-4-56h8M0-56v-9',ivory,1) +
        path(panes(-13,-13,9,3,1,1)+panes(-7,-25,5,3,1,1),a)+round(0,-64,1.4,ivory);
      break;
    case 'canal': {
      const stair = 'v-36h3v-5h3v-5h3v-4h5v4h3v5h2v5h1V-11H-10';
      const bell = 'v-36q5-1 6-8h-2l6-5 6 5H4q1 7 6 8V-11H-10';
      s = repeat(6,i => {
        const x = [-65,-44,-23,22,43,64][i], h = [-8,-15,-3,-9,-14,-6][i];
        return '<g transform="translate('+x+' 0) skewX('+(i%2?2:-3)+')">' +
          path('M-10 '+h+(i%2?stair:bell)) +
          line('M-10 '+(h-36)+'h20M-9 '+(h-21)+'h18M-9 '+(h-36)+'v30',i%2?a:b,.9) +
          path(panes(-7,h-33,3,6,3,6)+panes(-7,h-19,3,6,3,6)+'M-1 '+(h-42)+'h3v4h-3z',i%3?gold:b,.88) + '</g>';
      }) + path('M-76 0v-11h36Q0-24 40-11h36V0H24Q20-11 0-11T-24 0') +
        line('M-76-11h36Q0-24 40-11h36M-25 0Q-20-12 0-12T25 0',ivory,1) +
        line('M-40-15Q0-28 40-15M-9-17v-11M9-17v-11',ink,1.7) +
        round(-9,-29,2,gold)+round(9,-29,2,gold);
      break;
    }
    case 'pagoda':
      s = path('M-39 0v-3h7v-3h8l10-39h28L24-6h8v3h7v3') +
        line('M0-49v-17',gold,1.4)+path('M-3-57h6l-3 5M-2-61h4l-2 4',gold) +
        repeat(3,i => '<g transform="translate(0 '+(-48+i*16)+') scale('+[.72,.88,1][i]+' 1)">' +
          path('M-24 10V-1h48v11M-40-5Q-28 1-6-9l6-4 6 4Q28 1 40-5L31 3H-31') +
          line('M-40-5Q-28 1-6-9l6-4 6 4Q28 1 40-5M-34 2h68M-27 10h54',gold,1) +
          path(panes(-20,4,11,4,2,5),ivory)+
          line('M-31 3v11M31 3v11',gold)+
          path('M-31 5c-4 0-4 7 0 7s4-7 0-7M31 5c-4 0-4 7 0 7s4-7 0-7','#ef4324')+
          line('M-31 6v5M31 6v5',gold,1.4)+'</g>')+
        line('M-37-2h74M-24-5h48',a,1);
      break;
    case 'palace':
      s = both(path('M0 0v-57c8 8 23 12 15 23h5v3h-3v10h14v-8h-3v-2h3c-4-7 3-9 6-14 3 5 10 7 6 14h3v2h-3v13h20v-6h-2l5-10 5 10h-2V0')+
        line('M0-57Q13-43 8-34M0-34h20M17-31H0M0-58v-7M37-44v-7M28-31h18M17-21h14M43-16h20M0-23h17',gold,1)+
        path(panes(2,-29,4,4,2,5)+panes(33,-28,3,3,2,9)+panes(46,-13,4,4,2,9),gold)+
        path('M19-3v-9q0-4 5-6 5 2 5 6v9M32-3v-9q0-3 5-5 5 2 5 5v9',a,.8)+
        line('M0-58C12-48 21-45 15-34M43-31Q56-12 66-32M17-31Q24-18 31-29',b,1)+
        path(panes(2,-3,17,4,2,1),ivory)+
        path('M17-31q1 6 3 4 1-2 1-3M24-24q2 5 3-1M46-27q2 5 3 1M53-22q2 5 3 0M59-25q2 5 3 0',gold)) +
        path('M-10 0v-10Q-12-15 0-21Q12-15 10-10V0',gold)+
        path('M-8 0v-10Q-9-14 0-19Q9-14 8-10V0',ink)+
        path('M-7-6Q0 5 7-6M0-7q-5-2 1-8-1 4 1 5t-2 3',lamp)+round(0,-9,1.5,ivory);
      break;
    case 'capitol':
      s = both(path('M0 0V-58h3v6Q15-49 16-34h3v2h-2v10h13v-4h22v3h6v3h11v20')+
        path('M0-52Q14-49 15-35H0M0-32h16v11H0M30-23h24v20H30',ivory,.69)+
        line('M0-51Q6-48 6-35M0-51Q11-48 11-35M0-48Q10-47 13-43',ink,.8)+
        line('M0-52h4M0-35h18M0-33h18M0-22h30M30-26h22M28-23h28M56-20h13M25-3h44',ivory,1)+
        path(panes(1,-32,4,4,2,9)+panes(31,-20,6,4,2,16))+
        path(panes(20,-18,2,5,2,5)+panes(58,-16,2,5,2,5)+panes(58,-9,2,5,2,5),a))+
        path('M-4-57 0-61 4-57M-1-60v-5h2v5M-24-14 0-23 24-14v2h-48')+
        path('M-20-15 0-22 20-15M-3-57h6v4h-6',ivory)+
        path(panes(-18,-12,10,4,2,10),ivory)+
        line('M-24-13h48M-22-3h44M-26-1h52',gold,1.5);
      break;
    case 'cityhall':
      s = both(path('M0 0v-66l3 10 5 7H6v7h5v3H9v9h16v-6h4v7l5 8v11h12v-8l9-6 10 6v18')+
        path('M0-21h33v21H0M47-17h17V0H47','#973c3c')+
        path('M0-48h6v6H0M0-39h9v11H0M0-28h2v7H0',ivory)+
        path('M1-42v-3q1-4 3 0v3M6-28v-8h2v8')+
        line('M0-49h8M0-40h11M0-28h9M0-21h34M46-18h19M34-10h12M0-12h33',ivory,1)+
        path(panes(10,-19,4,6,3,5)+panes(10,-9,4,6,3,6)+panes(49,-15,3,5,2,6),gold))+
        round(0,-34,4,ink)+line('M0-37v3l2 1',ivory,1)+
        path('M-11-19 0-27 11-19M-7 0v-18H7V0',ivory)+
        path('M-4 0v-11a4 4 0 018 0V0')+line('M-11-19h22M-4-10h8',a);
      break;
    case 'sydney':
      s = path('M-77-7v-4h75v4M-72 0v-25h7V0M-14 0v-25h7V0')+
        line('M-70-10Q-39-69-9-10M-70-10Q-39-57-9-10',ink,2)+
        line('M-65-10v-9l4-6v15m5 0v-20l5-3v23m6 0v-25h6v25m6 0v-25l5 2v23m5 0v-19l5 5v14',ink,1)+
        line('M-70-10Q-39-69-9-10M-76-10h63',gold)+
        path('M-26 0v-4h6v-4h10l7-9h59l10 11h8v6')+
        path('M31-14Q42-49 72-41L57-11M-3-12Q-12-34-30-34Q-7-40 11-15',b)+
        path('M35-14Q54-43 72-41L57-11M-3-12Q-12-34-30-34Q-10-29 8-15',ink,.6)+
        path('M22-14Q26-37 12-61Q35-55 46-18M2-13Q2-32-10-50Q16-44 27-17',ivory)+
        path('M22-14Q26-37 12-61Q31-40 34-14M2-13Q2-32-10-50Q7-36 12-13',a,.87)+
        path('M33-10Q40-34 64-30L54-10M13-12Q3-27-19-26L-9-12',ivory)+
        path('M39-10Q47-25 64-30L54-10M13-12Q3-27-19-26Q-4-22 0-12',a)+
        line('M22-15Q26-37 12-61M2-13Q2-32-10-50M33-10Q40-34 64-30M13-12Q3-27-19-26',ivory,.9)+
        line('M-19-6h84M-25-3h94M-9-11h63',gold,1)+
        path(panes(-6,-10,17,4,2,3),b);
      break;
    case 'marae':
      s = path('M-52-21l28-26 7 4 23-21 19 24 7-6 24 26V0H-50',ink,.39)+
        path('M-11-49 6-64 20-46 8-55 6-49 2-56',ivory,.82)+
        path('M-77 0v-13l11-10 4 3 17-19 14 16 11-6 38 15 19-16 7 4 14-19 19 24V0',ink,.68)+
        path('M-58-24l13-15 10 12-9-6-3 6-1-4M43-24l15-21 13 17-11-9-3 7-3-4',b,.9)+
        path('M-76 0v-9q18 6 31-6l21 9h49l25-9 26 6v9')+
        path('M-30 0v-19L0-36 30-19V0')+
        path('M-25-3v-14L0-31 25-17v14',a,.5)+
        path('M-20-4v-11h10v11M2-3v-18h12v18',gold)+
        line('M-15-15v11M-20-10h10M7-21v18M-25-17 0-31 25-17',ink,1.7)+
        line('M-34-16 0-36 34-16M0-36v-5M-29-19V0M29-19V0','#ce5737',3)+
        line('M-34-18 0-38 34-18M-27-3h54',ivory,1)+
        path('M-59-3q4-10 3-20l3 1q0 14-3 19M-54-24q-13-10-17 2 11-4 17 1-13-1-15 7 9-5 15-7 9 0 13 6-1-8-12-8 6-5 14-1-4-10-15 0M47 0q5-10 3-18h3q2 10-3 18M51-18q-8-9-14 0 7-2 14 2-11 0-12 7 6-6 12-7 9-2 14 3-4-8-14-5 9-5 13-2-7-8-13 2')+
        path('M-44-2q-1-4 3-6-1-3 1-5 1 6 5 8l-1 3',lamp)+
        path('M-43-2l3-6 2 6',ivory)+
        line('M-45-1q-1-6-3-6c-3-3 1-5 2-2M-34-1q0-5 2-6c3-3-1-5-2-2',lamp,1)+
        repeat(3,i=>'<g transform="translate('+[-48,-32,21][i]+' 0)">'+round(0,-8,2,ink)+path('M-3 0q0-12 6 0')+'</g>');
      break;
    case 'mill':
      s = path('M-74 0v-14h9v-25h5V0M-74-39v-4h35v4M67 0v-45h5V0M34-45v-4h43v4')+
        line('M-62-20v-36l-12 13h35l-23-13M-48-39v10q3 2 0 3M69-20v-40L34-49h43l-8-11M44-45v16l-3 4h6l-3-4',ink,1.5)+
        line('M-74-42h35M34-48h43M-64-34l3 3-3 3 3 3-3 3M68-41l3 4-3 4 3 4-3 4',a)+
        path('M-49 0l3-52h7l3 52M-35 0l3-62h7l3 62M-17 0l3-45h7l3 45M-58 0v-21l19-12v12l19-12v12l19-12v12l19-12v12l19-12v12h19v21')+
        path('M-46-49h7v6h-7M-32-59h7v6h-7M-14-42h7v6h-7',b)+
        line('M-58-21l19-12v12l19-12v12l19-12v12l19-12v12l19-12v12h19',lamp,1.5)+
        path(panes(-55,-17,22,5,3,6),gold)+
        path(panes(-55,-9,22,5,3,4),a,.7)+
        round(-29,-63,1.4,'#ff4521')+round(69,-60,1.3,ivory)+round(-62,-56,1.3,ivory);
      break;
    case 'castle':
      s = path('M-75 0Q-50-7-43-5l2-19-6-3q15-9 13-28 1 21 9 24l5-3 1-12h4l1 10 8 7 5-19 10-7 2 8 3 23 8-6-3-8q9 2 15-28-3 25 7 29l-5 2 3 16 6 2-8 3 1 8Q58-4 75 0M-17-31l13-6q9-18 5-25 6 9 5 15l17 18')+
        path('M-40-24l10-3 1 20-13 1M-21-23l19-17 16 18v16h-33M24-34l9-2 3 27-11 1','#49224c')+
        line('M-47-27q15-9 13-28M-25-20l23-22 20 22M19-38q9 2 15-28M21-35l20-2M-46-25l18-4M-24-9l42-2M-45-9l-15 3',b,1)+
        path('M-39-12l1-7q1-6 4-1l1 7M-16-14v-6q2-7 5 0v6M7-14v-6q2-7 5 0v6M26-25l-1-5q2-6 4 0v5M28-13l-1-6q1-6 4-1l1 7M-7-2v-9q3-11 9-1L1-2',lamp)+
        round(-2,-28,4,lamp)+line('M-6-28h8M-2-32v8M-3-15v13M-36-21v9M-14-22v9M10-22v9',ink,1.3)+
        path('M-65 0l4-20-13-14 10 8-2-12 6 16 6-5 3-9-1 10-7 8-1 18M56 0l-6-25-8-7 9 4 3 7 7-9 3-14 1 12 9-5-9 9-9 12 5 16');
      break;
    default: return '';
  }
  return '<g>'+s+'</g>';
}
