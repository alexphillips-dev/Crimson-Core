'use strict';

// A low view along a cherry walk. Tree spacing and paving share a vanishing point.
module.exports = ({ink,gold,n,fade,p,l,r,box,turn,drift,stamp,sky,moon,petals,at,colorRamp,brush}) => {
  const cloud = colorRamp('pink','#fff5dc','#ffafc1','#bf527f');
  const bunch = stamp('spray',p(cloud,'M-64-1Q-75-28-46-34Q-41-61-7-52Q11-77 40-43Q70-43 71-16Q92 8 57 26Q35 57 11 34Q-8 53-31 31Q-71 36-64-1Z')+
    // Compound flower silhouettes keep the canopy lightweight when repeated.
    ['#fff0d9','#fe9dbd','#da6589','#ffd4dc'].map(c=>p(c,r(5,()=>
      `M${n(136)-68} ${n(83)-46}q-15-6-5-10q-5-11 4-7q9-5 10 5q11 3 3 7q-4 8-12 5Z`))).join(''));
  const limb = stamp('limb',p('#632842','M-22 0Q13-125-36-171L-153-224-39-187-110-301-12-203 2-335 17-234 97-319 21-203 154-254 95-206Q-11-142 33 0Z')+
    l('#b7575e','M-5-16Q29-149 56-193M45-190L114-231 149-266M-37-177L-79-200-109-242-173-245M-11-195L-18-266 22-300',6)+
    r(15,i=>bunch(-174+(i%5)*84+n(23),-209-Math.floor(i/5)*62-n(36),.63+n(55)/100)));
  const tree=stamp('tree',fade(.38,p('#511d3e','M-100 0L-469 83-47 36 41 31 103 4Z'))+
    p(colorRamp('bark','#7f384f','#351b32'),'M-94 12Q-39-42-35-188T-151-428L-243-521-55-409-42-559 27-408 183-525 65-378Q-21-110 56-27L98 9 22 0 53 25-35 4Z')+
    l('#d27868','M29-14Q3-78 31-284T188-523M-21-37Q-1-184-35-244M-64-38L-49-124M-41-386L-148-449',6)+
    l('#281327','M-36-6Q-10-106-17-126M-17-265L-34-351-137-421M18-354L57-406',10)+
    limb(-91,-428)+at(103,-413,turn(39,limb(0,0)))+at(-65,-348,turn(-44,limb(0,0)),.92)+
    r(8,i=>bunch(-136+i*42,-461-n(76),1.23+n(53)/100)));
  const lantern=stamp('bollard',box(ink,-5,-93,10,93)+box(gold,-17,-128,34,41)+
    l(ink,'M-17-86V-128H17V-86ZM0-86V-128M-24-128H24',5)+p(ink,'M-25-128L0-149 25-128Z'));
  const avenue = r(6,i=>{
    const depth=[.16,.27,.44,.69,1.02,1.53][i], x=1370-Math.round(depth*380), y=555+Math.round(depth*415);
    return tree(x,y,depth)+at(2740-x,y,tree(0,0),'-'+depth+' '+depth)+
      lantern(x+Math.round(72*depth),y+7,depth)+lantern(2740-x-Math.round(72*depth),y+7,depth);
  });
  return sky('#6084ba','#ffccad','#e99892')+moon(1370,495,84)+
    p('#b07b8d','M0 430Q384 211 736 398T1175 459Q1368 603 1542 475T1920 413V659H0Z')+
    box(colorRamp('lawn','#e5b66d','#73936a','#285249'),0,555,1920,530)+
    p(colorRamp('walk','#fff5c9','#f2b59c','#a16c75'),'M1370 547L1862 1080H878Z')+
    l('#ac6b65',r(17,i=>`M${1370-i*i*1.8} ${565+i*i*2}h${i*i*3.6}`),3)+
    fade(.18,l('#7c345e','M1370 550L1222 1080M1370 550L1548 1080',4))+
    avenue+fade(.28,drift(16,1,10,p('#fff6ba',r(75,()=>`M${660+n(1260)} ${686+n(420)}q35-13 69-8q-31 13-69 8`))))+
    p('#203d39','M0 913Q505 868 779 1003L846 1080H0Z')+
    brush(64,933,465,128,108,'#203d39')+brush(76,1082,742,141,138,'#203139')+
    brush(1821,1087,120,156,41,'#244236')+
    r(58,()=>bunch(438+n(1500),947+n(176),.03+n(10)/100))+petals('#fff2e8',87);
};
