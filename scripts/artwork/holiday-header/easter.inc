    case 'easter': {
      sky=gradientSky('#71619c','#dcafa9','#fff6cf');
      above=sun(-93,52,29)+clouds(.28);
      far=fade(.58,ridge(49,107,14,7,'#654368'))+scene(cabin,118,61,1.35)+grove(173,62,1.1)+grove(-311,64,.85);
      ground=meadow(62,'#648851')+at(0,-27,1,fence(76,16,'#f9d596'));
      const cane=save('petal',l('M0 0q3-24-6-32','#41673e',2)+at(-6,-32,.74,flower));
      mid=plane(90,32,1.15,97,cane)+at(-17,84,.89,act('bunny',5.6,at(0,-35,1,emblem)))+
        r(10,i=>scene(egg,(i%2?1:-1)*(83+i*38),77+i%2*9,.5+i%3*.16));
      close=at(74,40,.82,act('bank',3.8,act('flap',1.25,p('M0 0Q-32-36-23-5T0 0Q26-36 20-4T0 0Z','#ff8750'))+l('M0-6V8',ink,2)))+
        band('buds',235,80,20,r(9,i=>at(12+i*26,106,.26+i%4*.11,cane)));
      drift(flower,'float',.25);
      break;
    }
