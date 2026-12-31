'use strict';

module.exports = ({shadow,grain,a,b,ink,emblem,dark,paper,gold,n,p,l,e,d,r,box,turn,sway,colorRamp,stamp,
  amber,sky,banner,lantern,petals,crowd,at}) => {
  const balcony=stamp('balcony',box('#473052',0,0,347,388)+
    r(3,i=>at(27+i*105,46,p(gold,'M0 162V41A35 35 0 0 1 70 41V162Z')+
      l(ink,'M35 13V162M0 41H70M0 87H70',8)+box(ink,-22,52,17,112)))+
    box(ink,-21,217,387,28)+l(ink,'M-21 141H366'+r(26,i=>'M'+(i*15-21)+' 141v76'),7)+
    banner(-15,154,375,113,15,i=>d(i%2?a:b,0,0,8))+lantern(173,298,1.38));
  const horn=p(gold,'M-261-11H-47Q54-17 155-148V152Q36 16-47 17H-261Z')+
    l('#bf6231','M-192-86V71Q-193 116-148 116H17Q89 113 71 44M-141-86V114M-88-86V115',20)+
    l(paper,'M-204-81H-181M-155-81H-128M-102-81H-76M-234-5H-15',9)+
    e('#ffda77',154,2,45,152)+e('#8a3227',158,1,30,130)+d(amber,153,-4,119);
  const drum=stamp('drum',box('#7440b0',-82,-115,164,123)+
    l(gold,'M-82-104L-62 0-20-104 11 0 43-104 70 0M-84 0H84',6)+
    e(gold,0,-111,88,22)+e(ink,0,-112,78,14)+at(0,-51,emblem,1.2)+
    l(paper,'M-51-116L21-180M36-122L-51-194',5)+d(gold,-55,-117,8)+d(gold,36,-122,8));
  const parade=p('#321144','M811 692Q1273 505 1831 728L1784 908H862Z')+
    l(gold,'M830 693Q1270 514 1831 729M860 891H1787',9)+
    r(9,i=>at(922+i*102,774+n(12),emblem,1.39))+r(3,i=>at(976+i*348,898,d(ink,0,0,56)+d(gold,0,0,35)+d(ink,0,0,17)));
  return sky('#161032','#643662',ink)+r(12,i=>balcony((i%6)*347,Math.floor(i/6)*388))+box(colorRamp('avenue','#5d2b59',ink),0,766,1920,314)+
    l(ink,r(6,i=>'M0 '+(786+i*56)+'H1920'),4)+grain(566,838,1261,212,118,a)+
    crowd(501,818,1430,86,dark)+shadow(1370,964,673,49)+parade+at(1317,517,turn(-15,sway(6,4,horn)),1.25)+
    drum(978,997,.88)+drum(1686,975,1.18)+drum(1816,1034,.82)+petals(gold,58)+banner(733,64,1219,233,54,i=>d([a,gold,b][i%3],0,0,9));
};
