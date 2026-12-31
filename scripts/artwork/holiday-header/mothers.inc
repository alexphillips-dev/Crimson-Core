    case 'mothers': {
      // A conservatory with a glass ridge, hanging baskets and a watering can.
      sky=gradientSky('#914f79','#ffbea8','#ffc897','#81be90')+glow(109,51,119,97,.67,'lantern');
      above=fade(.63,plane(86,69,1.2,37,leaves(0,-20,1.6,'#50714d')));
      far=band('glassRibs',128,0,100,l('M2 91V47Q2 13 64 0Q126 13 126 47V91M64 0V88M2 41H126',ink,2)+
        l('M12 43Q16 17 64 1M117 43Q114 17 64 1',cream));
      ground=floor(79,'#472038')+rect(-3000,78,6000,3,'#e78773');
      const pot=p('M-15-23H15L11 0H-11Z','#aa364e')+rect(-17,-23,34,4,'#ea7257')+
        leaves(0,-25,.67,'#145644')+l('M0-17Q-16-50-9-56M3-17Q13-30 15-47',ink,1.6)+
        at(11,-45,.88,flower)+at(-11,-55,.93,flower);
      const basket=save('basket',l('M0 0L-13 30M0 0L13 30',ink,1.5)+at(0,49,.85,pot));
      mid=r(4,i=>at((i%2?1:-1)*(133+57*i),18,.87+i*.075,act('sway',5+i,at(0,5,1,basket)+l('M0 0V5',ink,1.5),i)))+
        r(4,i=>l('M'+(i%2?1:-1)*(133+57*i)+' 0V18',ink,2))+
        at(0,78,1,rect(-18,-22,36,22,'#cd5c4a')+l('M0-22V-45M0-25L-24-34M0-25L24-34',ink,2)+at(0,-39,.98,act('bloom',9,emblem)))+
        at(-74,78,1,p('M-16 0V-25H16V-19L42-36 47-29 14-4V0Z','#0c5346')+l('M-14-22Q-51-13-13-3',ink,5))+
        at(69,78,.94,pot);
      close=band('fern',246,70,30,r(9,i=>at(i*26+11,106,.53+i%4*.13,rot((i%3-1)*22,p('M0 0Q-18-31 0-38Q18-17 0 0Z',i%2?'#165b43':'#0b382a')))));
      break;
    }
