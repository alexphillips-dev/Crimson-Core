    case 'oktoberfest': {
      sky=gradientSky('#073878','#4398bd','#ffb364','#814629');
      above=sun(168,39,22)+clouds(.26);
      far=city('old');
      const pavilion=save('pavilion',rect(-50,-35,100,35,'#294b69')+windows(-49,-33,9,11,27,gold)+
        p('M-65-32L-38-56H38L65-32Z',cream)+
        p(r(7,i=>'M'+(-56+i*17)+' -32l'+(15-i*5)+'-24h5l'+(-14+i*5)+' 24Z'),'#1171bc')+
        l('M-53-31H53M-44-55H44',b,2));
      ground=floor(78,ink)+plane(85,122,1.14,151,pavilion);
      const pretzel=l('M0 19C-63 22-32-41-6-8L16 18M0 19C63 22 32-41 6-8L-16 18','#8d3c12',9)+
        l('M0 18C-61 19-31-40-6-8L14 17M0 18C61 19 31-40 6-8L-14 17',b,6)+
        p('M-19-18h3v2h-3ZM-30-3h3v2h-3ZM21-16h3v2h-3ZM28 3h3v2h-3ZM-6 17h3v2h-3Z',cream);
      mid=at(0,81,1.29,pavilion)+p('M-65 44L0 11 65 44V86H-65Z',ink)+
        l('M-70 45L0 10 70 45',a,3)+boxes(2,-60,48,108,12,33,gold)+
        at(0,51,.93,act('sway',4,pretzel))+at(0,69,1,act('twinkle',4,boxes(9,-41,6,10,3,3,a)))+
        rect(-1,2,2,9,ink)+at(0,2,1,act('flag',5,p('M0 0H32L18 6H0Z',a)));
      close=band('diamonds',36,89,11,p('M0 89H36V100H0Z',cream)+
        p('M0 89H9L18 100H9ZM18 89H27L36 100H27Z','#168bd5'))+
        r(4,i=>at((i%2?1:-1)*(84+(i>>1)*160),0,i%2?1:'-1 1',bulbs(0,0,1,14,a)));
      break;
    }
