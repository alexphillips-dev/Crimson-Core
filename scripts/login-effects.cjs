'use strict';

// Compose at build time. Coordinates leave the quiet, shaded left third
// for the native form. The runtime mirrors the whole painting for right login.
module.exports = function illustrate(id, helpers) {
  const {landmark,a,b,ink,emblem,glint,night,high,low,black,defs,roll,dot,oval,at,line,fill,
    motion,layer,group,symbol,use,gradient,repeat,mix} = helpers;
  const shines = 'url(#halo)', flare = 'url(#glow)', sun = 'url(#sun)', gold = '#ffda80';
  const glow = (x,y,r,c=glint) => dot(shines,x,y,r) + dot(c,x,y,r*.105);
  const anim = (type,values,duration,body) => '<g><animateTransform attributeName="transform" type="' +
    type + '" values="' + values + '" dur="' + duration + 's" repeatCount="indefinite"/>' + body + '</g>';
  const drift = (x,y,seconds,body) => anim('translate','0 0;'+x+' '+y+';0 0',seconds,body);
  const rotate = (seconds,body) => anim('rotate','0;360',seconds,body);
  const around = (n,body) => repeat(n,i=>group('transform="rotate('+i*360/n+')"',body));
  const arc = (r,c,w,dash) => '<circle r="'+r+'" fill="none" stroke="'+c+'" stroke-width="'+w+
    '" stroke-dasharray="'+dash+'"/>';
  const gleams = (count,x,y,w,h) => motion('glint',repeat(count,()=>use('star',x+roll(w),y+roll(h),.45+roll(16)/10)));
  const moon = (x,y,r) => dot(flare,x,y,r*1.9)+dot(sun,x,y,r);
  const sunbeams = (x,y,count) => at(x,y,layer(.11,rotate(145,fill(glint,repeat(count,i=>{
    const p=i*2*Math.PI/count;
    return 'M0 0L'+Math.round(Math.sin(p)*970)+' '+Math.round(Math.cos(p)*970)+' '+
      Math.round(Math.sin(p+.071)*960)+' '+Math.round(Math.cos(p+.071)*960)+'Z';
  })))));
  const birds = (x,y,count,c=ink) => at(x,y,drift(90,-35,19,repeat(count,i=>at(i*47,Math.round(Math.abs(i-count/2)*22)+roll(32),
    fill(c,'M-22-9Q-5-14 0-3Q12-19 24-13Q7-10 1 3Q-11-8-22-9Z'),.65+roll(10)/10))));
  const starlines = (pts,c) => line(c,'M'+pts.map(p=>p.join(' ')).join(' '),2) +
    motion('light',pts.map(([x,y],i)=>glow(x,y,21+i%3*13)+use('star',x,y,1.8)).join(''));
  let sky='', main='', near='', terrain='', frame='', rail='';
  const island = fill(ink,'M829 737Q989 718 1070 682L1178 668 1280 659 1476 666 1653 704 1863 737Z') +
    line(high,'M1098 681L1219 668 1448 671 1543 687M1190 708H1529M1147 717H1232',3);
  const ground = (x,y,s,shape=emblem) => island + at(x,y,shape,s);
  const lantern = fill(ink,'M-22 6L-16-24H16L22 6V33H-22ZM-9-25V-38H9V-25Z')+
    fill(gold,'M-13 6H13V26H-13Z') + line(black,'M0 6V27',2)+dot(shines,0,14,53);
  const candle = fill(glint,'M-7 0V-29H7V0Z')+fill(gold,'M0-29Q-12-36 2-53Q12-34 0-29')+dot(shines,0,-36,39);
  const vigil = (x,y,n) => motion('light',repeat(n,i=>at(x+(i-n/2)*38,y+roll(19),candle,.5+roll(8)/10)));
  const banner = (y,swag,pendant) => {
    const cord = 'M537 '+y+'q352 '+swag+' 704 0t704 0';
    const trail = repeat(27,i=>{
      const x=582+i*51,t=(x-537)/704%1;
      return at(x,Math.round(y+(x<1241?1:-1)*swag*2*t*(1-t)),pendant || fill(i%2?a:b,'M-18 0L0 37 18 0Z'));
    });
    return line(ink,cord,3)+drift(0,4,6,trail);
  };
  const mill = at(900,694,fill(ink,'M-65 0L-32-209 0-252 32-209 65 0Z')+
    line(b,'M0-72v29M0-132v15',11)+at(0,-194,rotate(26,around(4,
      fill(black,'M-4 0V-143H4V-9ZM4-143H33V-51H4Z')+line(high,'M11-140V-53M22-140V-53M6-80H32M6-101H32M6-126H32',2))))+glow(0,-194,19));
  const ship = fill(ink,'M-99-24H93L60 2H-64ZM-7-32V-172Q-57-115-75-32ZM1-32V-145L77-32Z')+
    line(a,'M-7-166V-32H-74M2-142L74-32H2M-81-16H74',3)+glow(-4,-169,19);
  const boat = (x,y,s) => at(x,y,drift(-53,4,15,ship+layer(.48,line(glint,'M-81 10H134M-48 18H59',3))),s);
  const blossom = (c) => around(5,fill(c,'M0 0Q-13-7-7-18L0-15 6-20Q16-8 0 0Z'))+dot(gold,0,0,5);
  function bough(c) {
    defs.push(symbol('bud',blossom(c)));
    return fill(black,'M1920 12Q1740 212 1520 145L1685 143Q1535 61 1445 73Q1578 42 1720 128Q1810 89 1840 0H1920ZM1908 43Q1840 225 1897 348L1840 260 1798 295 1832 223 1842 98Z')+
      drift(2,6,9,repeat(54,i=>use('bud',i<34?1470+roll(450):1804+roll(116),i<34?73+roll(105):120+roll(205),.4+roll(13)/10)));
  }
  const pagoda = (x,s) => at(x,701,fill(ink,'M-20 0V-210L0-323 20-210V0Z')+
    repeat(3,i=>at(0,-i*87,fill(ink,'M-101-113Q-51-83 0-148Q51-83 101-113L65-76V0H-65V-76Z')+
      line(a,'M-99-111Q-45-81 0-146Q45-81 99-111',3)+line(gold,'M-38-66V-38M-14-66V-38M14-66V-38M38-66V-38',8),1-i*.17)),s);
  const sparks = (x,y,c) => at(x,y,drift(9,-45,3.8,line(c,repeat(48,()=> 'M'+(roll(160)-80)+' -'+roll(235)+'l3 -8'),2)));
  const candles = ['memorial','remember','anzac','veterans','muertos'];
  const ice = ['winter','christmas','eve'];
  const meadow = ['valentine','mothers','spring','easter','midsummer','harvest','thanksgiving','patrick'];
  const desert = ['australia','october'];
  if (ice.includes(id) || meadow.includes(id) || candles.includes(id) || desert.includes(id) || id==='bonfire') {
    const frost = ice.includes(id), sand = desert.includes(id);
    const rim = frost ? '#b2dcff' : sand ? a : mix(a,ink,.64);
    defs.push(gradient('field',[[0,mix(rim,high,.47)],[.3,low],[1,black]]));
    terrain = fill('url(#field)','M0 737Q890 675 1270 717T1920 695V1080H0Z')+
      repeat(4,i=>at(i%2?1920:0,735+i*77,fill(mix(high,black,.32+i*.19),'M0 0Q810-78 1275 27T1920 4V327H0Z')+
        line(rim,'M0 0Q810-78 1275 27T1920 4',frost?5:2),i%2?'-1 1':1));
    if (frost || ['remember','patrick','easter'].includes(id)) {
      defs.push(gradient('path',[[0,rim],[.38,mix(high,rim,.71)],[1,low]]));
      terrain += fill('url(#path)','M1279 714C1654 781 1013 777 1140 834C1204 871 1631 882 1885 1080H1253C1361 964 992 919 1003 839C1013 782 1530 764 1279 714Z');
    } else if (!sand) {
      terrain += layer(.54,line(rim,repeat(83,()=> 'M'+(720+roll(1200))+' '+(770+roll(267))+'h'+(12+roll(67))),2));
    }
    if (meadow.includes(id)) terrain += drift(4,-2,6,line(ink,repeat(178,()=>{
      const x=roll(2)?720+roll(410):1514+roll(424), y=730+roll(303);
      return 'M'+x+' '+y+'q-6 -23 4 -'+(22+roll(30));
    }),3));
  }
  // Each vignette chooses a different focal action and horizon.
  switch(id) {
    case 'eve': {
      sky = moon(1420,285,161);
      const deer = fill(ink,'M-44 3L-12-11 11-10 31-38 46-41 56-32 37-28 30 0 53 18 54 23 18 8-10 8-34 29-42 29-22 6Z')+
        line(ink,'M33-34L20-56 21-67M27-44L9-53 6-61M19-56L10-66',4)+dot('#ff5348',55,-34,4);
      const sleigh = fill(ink,'M-215-31L-179-36-145-26-112-56Q-90-44-144-2H-195Z')+
        dot(ink,-149,-51,16)+fill(ink,'M-166-54L-145-81-128-52Z')+
        line(ink,'M-229 8H-132Q-112 8-121-3M-156 8V-12M-193 8V-14',5)+
        line(ink,'M-133-37Q4 6 78-49',2)+at(-41,-22,deer,.85)+at(66,-52,deer);
      sky += at(1402,301,drift(164,-71,16,sleigh),1.2);
      main = ground(1285,532,4.9);
      near = repeat(9,i=>at(991+i*79,800+roll(195),lantern,.8));
      break;
    }
    case 'christmas': {
      sky = sunbeams(1320,173,19)+moon(1320,392,205);
      main = island+fill(ink,'M1293 676V583H1347V676Z')+repeat(5,i=>{
        const edge=248-i*37;
        return at(1320,619-95*i,fill(mix(ink,'#046553',.19+i*.11),'M-'+edge+' 0L0-169 '+edge+' 0Q0-34-'+edge+' 0Z')+
          line('#c2fff0','M-'+edge+' 0L0-169 '+edge+' 0',3)+line(gold,'M-'+edge+' -38Q0 21 '+edge+' -38',3)+
          motion(i%2?'light':'glint',repeat(13,j=>glow(Math.round(edge*(j-6)/6),-9-Math.round(.81*(j-6)**2),j%2?31:47,j%3?gold:b))));
      })+glow(1320,113,121)+at(1320,111,rotate(48,around(5,fill(glint,'M-15-10L0-58 15-10 0 15Z'))));
      near = repeat(7,i=>at(981+i*95,748+roll(75),fill(i%3?b:gold,'M-35-48H35V0H-35Z')+
        line(glint,'M0 0V-48M-38-38H38M0-46Q-37-77-21-79Q-4-76 0-46Q21-86 27-71Q27-59 0-46',6),.63+roll(70)/100));
      break;
    }
    case 'winter':
      sky = moon(897,279,127)+at(1395,329,rotate(65,emblem),6.9);
      main = drift(31,0,16,repeat(8,i=>at(960+91*i,680,fill(ink,'M-36 0V-62H33V0Z')+
        line('#d9faff','M-42-52L0-94 41-52',8)+glow(0,-32,40),.76+roll(47)/100)));
      near = line(glint,'M920 774Q1290 673 1604 943M955 791Q1298 693 1589 961',4);
      break;
    case 'halloween':
      sky = moon(1388,339,224)+drift(-113,-47,13,repeat(8,i=>use('icon',1107+i*76,158+roll(197),1.7+roll(19)/10)));
      main = landmark('castle',1044,727,4.6)+ground(1420,552,4.15,emblem+motion('glint',fill(gold,'M-25-7-10-2-22 1ZM25-7 10-2 22 1ZM-20 12L-10 18 5 21 17 15 5 23-13 21Z')));
      frame = fill(black,'M1910 0V168L1873 230 1821 241 1851 221 1878 133 1803 92 1734 147 1628 107 1733 123 1749 85 1694 0Z');
      break;
    case 'countdown':
      main = fill(ink,'M1154 737V280L1314 59 1474 280V737Z')+
        line(a,'M1156 707V280L1314 59 1472 280V707M1170 547H1458M1170 582H1458',6)+
        repeat(5,i=>line(gold,'M'+(1203+i*56)+' 618v77',14))+
        at(1314,352,emblem+rotate(60,line(b,'M0 4V-28',.64)),5.1)+glow(1314,62,96);
      near = banner(71,109,at(0,7,glow(0,0,32)));
      break;
    case 'newyear':
      sky = sunbeams(1287,459,21)+moon(1287,459,171)+at(1287,317,drift(0,-51,14,emblem),5.6);
      main = birds(1200,374,7); near = boat(1470,873,1.23);
      break;
    case 'bastille':
      sky = layer(.33,anim('rotate','-12 1330 623;12 1330 623;-12 1330 623',9,
        fill(a,'M1320 627L780 0H965Z')+fill(glint,'M1320 627L1231 0H1394Z')+fill(b,'M1320 627L1680 0H1862Z')));
      main = landmark('paris',1320,735,9.4)+motion('glint',glow(1320,115,44));
      near = boat(1085,857,.75);
      break;
    case 'fourth':
      sky = at(1260,252,drift(0,-6,9,emblem),3.2);
      main = landmark('cityhall',1260,737,5.1);
      frame = repeat(4,i=>line(i%2?glint:b,'M600 '+(35+i*18)+'Q1220 '+(234+i*18)+' 1980 '+(-62+i*18),16));
      near = boat(1250,856,1.35)+boat(1530,793,.73);
      break;
    case 'festive':
      sky = at(1361,275,rotate(67,emblem),5.2);
      main = at(964,641,line(ink,'M-72 57L0-132 72 57',12)+rotate(32,arc(158,gold,4,'7 4')+arc(142,a,11,'2 6')+
        around(16,line(ink,'M0 0V-145',3)+dot(b,0,-151,9))));
      frame = banner(100,110);
      break;
    case 'carnival':
      sky = at(1310,372,anim('rotate','-6;6;-6',9,emblem),6.6);
      frame = banner(58,104)+banner(180,-75)+repeat(9,i=>line(i%2?a:b,'M'+(805+i*138)+' 0q-45 18 0 44t0 38t0 53',5));
      break;
    case 'kingsday':
      sky = at(1350,238,drift(0,-9,4,emblem),4.6);
      main = mill+repeat(9,i=>at(1040+i*94,730,fill(i%2?ink:night,'M-44 0V-156H-31V-181H-15V-204H15V-181H31V-156H44V0Z')+
        line(a,'M-21-142V-116M17-142V-116M-21-87V-61M17-87V-61M0-41V0',10),.78+roll(28)/100));
      near = boat(1276,864,.75); frame = banner(82,104);
      break;
    case 'labor':
      sky = at(1305,321,emblem,5.1)+sparks(930,577,a);
      main = landmark('mill',1115,735,4.3)+at(1534,549,rotate(32,around(16,fill(ink,'M-13-118H13V-78H-13Z'))+
        arc(79,ink,19,'537 0')+around(6,line(ink,'M0 0V-72',17))));
      near = drift(71,0,23,fill(ink,'M1030 850H1510L1465 882H1071ZM1130 822V762H1210V822Z')+
        repeat(6,i=>fill(i%2?high:ink,'M'+(1056+i*66)+' 849v-43h63v43Z')));
      break;
    case 'presidents':
      sky = moon(1320,413,264);
      main = landmark('capitol',1320,737,7.8)+birds(943,157,7);
      near = repeat(9,i=>at(1000+i*82,756,lantern,.62));
      break;
    case 'heritage':
      sky = sunbeams(1420,378,12)+birds(1130,124,9);
      main = ground(1327,429,7.2)+line(ink,'M995 686H1630M976 697H1649M960 710H1674',8);
      near = boat(1490,849,.87);
      break;
    case 'king':
      sky = sunbeams(1363,478,26)+at(1304,353,drift(31,-27,11,emblem),5)+birds(837,266,6,glint);
      main = island+line(ink,'M1283 663L1308 476H1324L1347 663Z',13)+glow(1317,477,38);
      break;
    case 'juneteenth':
      sky = sunbeams(1318,371,17)+at(1318,371,rotate(84,emblem),6.6);
      main = fill('#8a253b','M540 738Q1372 460 1920 644V738Z')+line(glint,'M540 738Q1372 460 1920 644',5)+birds(1430,213,5);
      break;
    case 'canada':
      sky = moon(1320,343,198)+at(1320,342,anim('rotate','-6;7;-6',11,emblem),5.2);
      near = drift(68,0,18,fill(black,'M1104 840Q1275 889 1443 840L1410 881Q1280 900 1138 879Z')+
        line(gold,'M1107 840Q1275 889 1439 840',4)+line(ink,'M1190 798L1288 923M1322 786L1418 902',10));
      frame = bough(a);
      break;
    case 'australia':
      sky = at(1340,260,emblem,5.5);
      main = fill('#954437','M760 715L851 622 915 604 964 543 1080 504 1313 489 1517 524 1590 581 1667 613 1801 735Z')+
        line('#f28a52','M915 604L964 543 1080 504 1313 489 1517 524 1590 581M1108 506L1068 642M1288 493L1264 560M1404 507L1513 651',5)+birds(1361,357,5);
      break;
    case 'october':
      sky = at(1286,286,emblem,4.8)+birds(927,112,7);
      main = repeat(5,i=>at(i%2?854+i*77:1480+i*69,729,fill(ink,'M-83 0L-27-82-21-226H23L30-68 93 0Z')+
        line(b,'M-83 0L-27-82-21-226H23',3),.45+roll(61)/100));
      break;
    case 'lunar':
      sky = moon(1065,312,111)+line(gold,'M1388 0V393',5)+at(1388,320,anim('rotate','-5 0 -48;4 0 -48;-5 0 -48',8,emblem),6.2);
      main = landmark('pagoda',944,736,6.5)+pagoda(1730,.67);
      frame = bough('#ec5751'); near = boat(1170,837,.71);
      break;
    case 'lanterns':
      sky = at(1390,283,drift(0,-76,14,emblem),5.2)+gleams(23,710,130,890,340);
      main = pagoda(1691,1.15)+line(ink,'M796 719Q1287 462 1712 707',29);
      near = drift(-71,7,16,repeat(17,i=>at(940+roll(720),782+roll(196),lantern,.39+roll(62)/100)));
      break;
    case 'midautumn':
      sky = at(1353,318,emblem,7.6)+birds(997,179,4);
      main = pagoda(884,.82);
      near = boat(1451,850,.71); frame = bough(gold);
      break;
    case 'diwali':
      sky = at(1320,416,layer(.45,rotate(94,around(20,line(gold,'M0-181Q-87-239 0-344Q87-239 0-181Z',3)+glow(0,-315,23)))));
      main = landmark('palace',1306,737,6)+ground(1320,470,5.9)+motion('glint',dot(shines,1320,344,172));
      near = drift(28,-5,11,repeat(14,i=>at(971+roll(634),775+roll(214),use('icon',0,0,2.6)+dot(shines,0,-8,43))));
      break;
    case 'lights':
      sky = at(1303,303,rotate(67,emblem),7.3)+starlines([[745,104],[857,195],[923,151],[984,273]],b);
      main = drift(9,-8,7,repeat(13,i=>at(737+i*92,497+roll(150),glow(0,0,47)+use('star',0,0,2))));
      break;
    case 'matariki': {
      const stars = [[884,216],[1034,356],[1089,137],[1192,314],[1310,245],[1408,362],[1566,174],[1642,280],[1734,142]];
      sky = drift(11,7,28,stars.map(([x,y],i)=>glow(x,y,i%2?86:63)+at(x,y,motion(i%2?'light':'glint',use('star',0,0,4.1)))).join(''));
      main = landmark('marae',1466,737,4.9);
      near = drift(-51,2,22,fill(ink,'M1068 805Q1340 908 1542 786L1524 826Q1343 931 1089 839Z')+
        line(ink,'M1113 826Q1072 752 1098 706M1521 821L1552 725M1214 806L1271 900M1314 808L1378 895M1415 807L1472 889',9));
      break;
    }
    case 'fathers':
      sky = moon(1534,255,126)+starlines([[812,155],[916,194],[1019,129],[1113,113],[1163,191],[1287,167],[1238,86],[1113,113]],glint);
      main = ground(1243,535,5.8)+sparks(1450,650,gold)+motion('glint',glow(1454,641,86));
      near = at(1160,840,lantern,1.2);
      break;
    case 'joint':
      sky = sunbeams(1414,428,23)+birds(1020,245,7);
      main = ground(1322,529,5.4)+at(1047,652,lantern,1.4);
      near = boat(1345,875,1.23);
      break;
    case 'bonfire':
      main = ground(1320,512,5.6)+sparks(1304,354,gold)+motion('glint',dot(shines,1320,435,149));
      near = repeat(8,i=>at(1013+roll(644),828+roll(188),fill(ink,'M-75 0L70-12 76 9-73 30Z')+dot(high,-72,15,15)));
      break;
    case 'memorial':
      sky = sunbeams(1319,452,15)+birds(853,181,6);
      main = ground(1320,479,6)+motion('glint',dot(shines,1320,362,164));
      near = vigil(1320,781,17);
      break;
    case 'remember':
      sky = moon(943,318,139);
      main = ground(1302,442,7.2)+motion('glint',dot(shines,1302,304,117));
      near = vigil(1050,793,6)+vigil(1548,815,7); frame = bough(a);
      break;
    case 'anzac':
      sky = sunbeams(1042,524,19)+moon(1042,524,133)+birds(1236,190,6);
      main = island+fill(ink,'M1270 675V639H1296L1315 278H1360L1376 639H1402V675Z')+
        line(gold,'M1296 639L1315 278H1360',4)+at(1337,544,emblem,2.7);
      near = repeat(12,i=>at(925+i*72,831+roll(98),line(ink,'M0 0V-63M-18-48H18',9)));
      break;
    case 'veterans':
      sky = at(1320,344,anim('rotate','-3;3;-3',10,emblem),5.2);
      main = birds(994,492,8)+island;
      near = repeat(11,i=>at(976+i*66,779,lantern,.78));
      break;
    case 'muertos':
      sky = at(1321,342,drift(0,-17,7,emblem),6.2);
      main = repeat(3,i=>fill(mix(low,black,i*.35),'M'+(1080-i*60)+' '+(535+i*62)+'h'+(480+i*120)+'v64H'+(1080-i*60)+'Z')+vigil(1320,551+i*62,10+i*2));
      frame = banner(83,89,use('icon',0,8,2)); near = vigil(1320,813,19);
      break;
    case 'valentine':
      sky = at(1271,288,drift(31,-49,12,emblem+line(ink,'M-22 11L-6 48H6L22 11',.8)+fill(ink,'M-9 45H9L7 54H-7Z')),5.2);
      main = drift(-8,-32,9,use('icon',898,451,6)+use('icon',1631,184,9));
      frame = bough(a);
      break;
    case 'mothers':
      sky = sunbeams(1332,435,14);
      main = island+fill(b,'M1104 372Q1208 574 1284 682L1372 671 1555 354Z')+
        line(a,'M1201 523Q1322 592 1453 524',18)+at(1334,355,drift(2,0,6,emblem),6);
      frame = bough(a);
      break;
    case 'spring':
      sky = moon(1102,361,199)+birds(832,104,9);
      defs.push(symbol('blossom',emblem));
      main = fill(ink,'M1331 710Q1455 520 1347 307L1454 398 1645 220 1521 469 1542 707Z')+
        repeat(28,()=>use('blossom',1244+roll(477),223+roll(218),.63+roll(24)/10));
      frame = bough(a);
      break;
    case 'easter':
      sky = moon(1256,418,233)+birds(1450,144,5);
      main = ground(1274,470,5.8);
      near = repeat(11,i=>use('icon',940+i*78,822+roll(171),1.8+roll(25)/10));
      break;
    case 'midsummer':
      sky = sunbeams(1315,372,27)+moon(1315,372,171);
      defs.push(symbol('daisy',blossom(a)),symbol('mint',blossom(b)));
      main = mill+line(ink,'M1316 188V718M1121 297H1513',18)+
        repeat(2,i=>at(i?1490:1142,324,anim('rotate','-6;6;-6',10,around(12,use(i?'daisy':'mint',0,-58)))))+
        use('daisy',1316,214,2.5);
      frame = banner(70,105,use('icon',0,0,1.6));
      near = gleams(44,818,643,954,314);
      break;
    case 'harvest':
      sky = moon(1360,393,218); main = mill+ground(1360,469,6.2);
      defs.push(symbol('wheat',emblem));
      near = anim('rotate','-2 1300 940;2 1300 940;-2 1300 940',8,repeat(28,i=>use('wheat',810+i*41,926+roll(123),1.36+roll(110)/100)));
      break;
    case 'thanksgiving':
      sky = birds(968,147,9)+moon(1483,348,159);
      main = ground(1290,527,5.5); frame = bough('#dd7638');
      near = repeat(8,i=>at(876+i*107,861+roll(104),emblem,1.35));
      break;
    case 'patrick':
      sky = at(1311,295,anim('rotate','-9;9;-9',12,emblem),4.9);
      main = island+fill(ink,'M1190 518H1449Q1483 680 1317 680Q1150 680 1190 518Z')+
        repeat(45,i=>dot(i%2?gold:'#ffac43',1203+roll(227),487+roll(48),14))+gleams(25,1206,429,224,101);
      break;
    default: throw new Error('Missing login vignette for '+id);
  }
  if (!terrain) rail = repeat(2,i=>at(i?1778:832,949,line(black,'M0 0V-234M-23-236H23',11)+at(0,-264,lantern,1.44)));
  return {sky,main,near,terrain,frame,rail};
};
