    case 'bastille': {
      sky=gradientSky('#0c1552','#665098','#ea656a',ink);
      above=fieldStars(32)+flare(71,31,.67,2.9)+flare(302,34,.8,5.2)+flare(-218,39,.85,1);
      far=city('old');
      ground=floor(78,ink)+band('stonepaving',50,78,22,l('M0 83H50M0 90H50M0 98H50M25 90V98M6 83V90','#5c475e'));
      mid=land('paris',-28,82,1.1)+at(-28,11,1,act('sweep',6,fade(.43,p('M0 0L-25-66 25-66Z',gold))))+
        r(2,i=>at(i?-148:135,85,1,
          rect(-42,-44,84,44,black)+windows(-39,-29,6,13,28,gold)+
          p('M-41-49H41L52-26H-51Z',cream)+boxes(8,-37,-49,10,5,23,'#c42336')+
          rect(-50,-27,101,4,'#c51d41')+boxes(18,-49,-26,5.5,3,2,b)))+
        plane(87,87,1.16,208,save('lamppost',l('M0 0V-46M-6-1H6',black,3)+lamp(0,-48,1.4)+
          p('M-7-51H7L4-43H-4Z',cream)+p('M0-63L-8-52H8Z',black)));
      const scooter=d(0,0,6,black)+d(25,0,6,black)+d(0,0,2,b)+d(25,0,2,b)+
        p('M-7-3Q1-20 9-6H14L19-22 26-4H6Z','#e51f44')+l('M7-8L14-21 20-19M13-20L3-16',black,4)+d(15,-26,5,ink)+
        lamp(24,-14,.4);
      close=at(0,92,1,act('glide',16,scooter,9,'--from:-462px;--to:462px;'));
      break;
    }
