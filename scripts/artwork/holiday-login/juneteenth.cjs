'use strict';

module.exports = ({brush,shadow,grain,a,b,ink,emblem,dark,night,gold,mid,pale,n,p,l,d,r,box,tween,drift,stamp,
  glow,sky,mist,hills,banner,petals,crowd,at}) => {
  const porch=stamp('porch',box('#692940',-150,-212,300,216)+p(ink,'M-182-198L0-332 182-198Z')+
    p('#af4239','M-124-213L0-303 130-213Z')+d(ink,0,-248,25)+d(a,0,-248,16)+
    l('#995138','M-101-219H112M-93-232H95M-62-252H66',3)+
    box('#f5c589',-116,-174,232,132)+l(ink,'M-89-181V-30M96-181V-30M0-181V-30M-118-117H117',8)+
    l(pale,'M-145-175H147M-120-168V0M120-168V0',11));
  const flag=at(1030,254,tween('skewY','0;4;0;-2;0',9,
    box('#182859',0,0,487,272)+p('#af263c','M0 166Q326 62 487 166V272H0Z')+at(253,126,emblem,3.06)));
  return sky('#290e38','#f17a6c','#ffd095')+mist(119,b,92,338,24)+
    hills(650,mid,104)+r(6,i=>porch(i*348,770,1+n(22)/100))+
    box('#183337',0,764,1920,316)+crowd(778,857,1195,48,night)+
    grain(672,797,1226,224,117)+l('#968366','M1030 227V971',12)+d(gold,1030,222,12)+flag+
    banner(377,50,1626,256,29,()=>glow(0,0,35))+banner(0,63,972,457,15)+
    shadow(1091,977,164,28)+box(ink,989,948,85,23)+box('#b88058',974,968,115,13)+
    at(1290,932,drift(0,3,8,r(3,i=>at(i*89,0,l(gold,'M0 0V-131',3)+glow(0,-106,18)+p([a,b,gold][i],'M-24-123Q0-147 26-123L0-78Z')))))+
    glow(1030,228,76)+crowd(376,1033,635,19,dark)+crowd(1415,1044,526,17,ink)+brush(451,1082,1462,56,122,dark)+petals(gold,42);
};
