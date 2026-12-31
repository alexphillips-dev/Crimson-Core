'use strict';

module.exports = ({shadow,a,b,ink,emblem,gold,n,p,l,d,r,box,turn,radial,sway,stamp,amber,sky,stars,sparks,
  candle,vigil,banner,bloom,petals,at}) => {
  const flower = stamp('marigold',bloom('#f27518')+at(0,0,turn(34,bloom(gold,'#c6411d')),.79));
  const lace = stamp('papel',d(ink,0,55,21)+at(0,54,radial(8,d(gold,0,23,4))));
  return sky('#220e35','#64204b',ink)+stars(80)+
    box('#5b1839',866,512,852,528)+box(ink,811,675,962,367)+box('#56192b',742,833,1106,248)+
    d(amber,1286,407,353)+shadow(1282,526,232,67)+at(1286,385,emblem,4.2)+
    r(3,i=>{
      const x=874-61*i,y=524+157*i,w=833+122*i;
      return box(a,x,y,w,5)+banner(x,y,w,113,Math.floor(w/33),()=>flower(0,0,1.03))+
        r(2,j=>candle(x+43+j*(w-86),y,3.23-i*.4));
    })+
    vigil(1290,828,15)+r(8,i=>at(883+i*116,882,radial(8,p('#ca692a','M0-4L-9-25 0-42 11-24Z'))+d('#f6ba68',0,0,13)))+
    r(92,i=>flower(630+n(1265),932+n(198),.43+n(145)/100))+
    r(2,i=>at(i?1592:972,515,box('#be541e',-49,-89,98,84)+l(gold,'M-53-88H54M-44-33H43',9)+
      l('#6b7b3b','M-21-88L-53-174M-16-89L19-196M22-88L77-183',9)+flower(-53,-174,2.2)+flower(19,-196,1.9)+flower(77,-183,2.02)))+
    banner(0,-10,942,362,7,i=>sway(4,4+i*.2,box(i%2?a:b,-55,0,112,109)+lace(0,0)))+
    banner(942,-10,978,301,8,i=>sway(6,5+i*.4,box(i%2?b:a,-52,0,105,117)+lace(0,0)))+
    sparks(1110,460,gold)+petals('#ffb12c');
};
