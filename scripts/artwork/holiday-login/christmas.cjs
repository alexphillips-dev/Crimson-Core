'use strict';

module.exports = ({shadow,grain,ink,dark,paper,gold,n,fade,p,l,e,d,r,box,turn,pulse,colorRamp,stamp,amber,
  glow,star,sky,stars,snow,fire,train,stone,at}) => {
  // The railway, parcels and stone hearth are separate depth planes.
  const pine = stamp('pine',p('#0d2443','M0 0L-78-7-44-64-67-54-28-132-49-121 0-239 45-120 21-132 62-51 49-62 83-7Z')+
    l('#d8eaff','M-40-139L0-236 31-156M-59-65-28-130M22-128 54-72M-71-16-44-57',6));
  const window = sky('#102951','#5479af','#ffc78b',636)+stars(86,359)+
    p('#dae5f9','M450 440L880 197 1021 308 1172 136 1538 402V700H450Z')+
    p('#556997','M450 440L880 197 855 262 998 370 1172 136 1149 223 1263 253 1538 402V700H450Z')+
    box('#dce4fa',0,568,1920,205)+r(17,i=>pine(396+i*79,612+n(92),.34+n(123)/100))+snow();
  const cedar = '#3c1b1d';
  const room = p(cedar,'M0 0H1920V800H0ZM580 680H1550V153L1282 0 580 213Z')+
    l('#762c1b','M543 675V202L1264-18 1590 170V685M823 132V681M1094 43V680M576 339H1570M574 670H1543',28)+
    l('#220e14','M540 676V189L1201-14M837 128V684M1109 38V680M576 325H1569',10)+
    stone(1542,0,385,760,'#784033')+p('#1f0b12','M1580 744V510C1580 364 1891 364 1891 510V744Z')+
    box(cedar,1490,296,430,47)+box('#ed9955',1490,297,430,6)+
    r(2,i=>at(1629+159*i,320,p('#ad1421','M-33 0H29V84L61 116Q53 167 6 140L-36 104Z')+box(paper,-39,0,78,28)))+
    fire(1737,693,1.36)+l(ink,'M1603 709H1878M1615 676L1813 707M1651 707L1831 686',18)+
    box(colorRamp('oak','#995224','#28141a'),0,752,1920,328)+
    l(cedar,r(15,i=>'M'+(500+i*75)+' 752L'+(i*169)+' 1080'),4)+
    fade(.71,e(amber,1680,770,459,202));
  const tree = at(1278,0,box(cedar,-29,600,58,176)+r(7,j=>{
    const i=6-j,w=72+i*32;
    return at(0,221+i*82,p(i%2?'#103929':'#194831',`M-${w} 0L0-175 ${w} 0l-61-9 20 23-92-15L0 16-${w-24} 0Z`)+
      l(gold,`M-${w-31}-32Q0 26 ${w-31}-32`,5)+
      pulse(2.7+i*.36,r(9,k=>glow(Math.round((k-4)*(w-31)/4),-4-Math.round(1.8*(k-4)**2),31+i*2)))+
      r(3,k=>at(Math.round((k-1)*w*.51),-54+n(19),d('#ab132b',0,0,14)+d(paper,-4,-5,3))));
  })+d(amber,0,73,122)+star(0,79,5.8)+glow(0,78,44));
  const presents = r(8,i=>at(927+98*i,761+n(60),box(i%2?'#ae2437':'#e99142',-41,-78,82,78)+
    l(paper,'M0-85V0M-46-68H46M0-78Q-55-121-19-118L0-78Q44-138 43-104Q44-87 0-78',6)));
  const toy = stamp('soldier',box(dark,-12,-63,23,63)+box('#be2c2d',-19,-90,38,45)+
    box(gold,-13,-116,26,26)+box(ink,-15,-151,31,36)+box(gold,-15,-122,31,5)+
    l(dark,'M-6-112V-106M6-112V-106M-11-99H11',3)+l(gold,'M-11-80H11M-11-66H11M-22-49V-80M22-49V-80',5));
  const runners=r(13,i=>at(848+i*87,1028,turn(45,box('#e2ab75',-24,-24,48,48)+box('#a0232e',-15,-15,30,30))));
  return window+room+grain(629,766,1291,277,117,'#eb9a55')+shadow(1275,803,449,69)+tree+presents+
    toy(874,801,1.34)+toy(1708,822,1.11)+e(ink,1260,916,752,49)+
    p('#7a1425','M721 968H1920V1080H611Z')+runners+l('#a65536','M696 979H1920M663 1071H1920',8)+
    box(gold,0,926,1920,6)+train(1330,925,1.25,18,810);
};
