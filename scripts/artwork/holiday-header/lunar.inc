    case 'lunar': {
      // A puppet dragon carried through the lantern market.
      sky=gradientSky('#360d26','#a62022','#d75329',ink);
      above=fieldStars(34)+flare(181,33,.83,1.2)+sun(-50,37,28);
      far=fade(.6,city('domes'))+land('pagoda',144,77,.94)+land('pagoda',-173,80,.74);
      const shop=save('shop',rect(-46,-48,92,48,ink)+p('M-61-58Q-39-45-21-65H18Q43-47 61-58L42-44H-42Z',black)+
        l('M-58-56Q-41-47-22-62M-48-46H48M-47-11H47',b,1.1)+windows(-34,-36,6,11,21,'#d33e25')+
        at(-40,-41,.71,motif)+at(41,-41,.71,motif));
      ground=floor(79,ink)+plane(88,116,1.16,257,shop)+
        r(2,i=>at((i?-1:1)*111,0,1.21,act('sway',4+i,l('M0 0V9',b)+at(0,25,1.71,motif),i*2)));
      const segment=save('scales',p('M-12-8L-7-21 1-11 10-18 13-5Z',gold)+d(0,0,13,'#ce291c')+
        p('M-12-8Q0 2 12-8Q1 8-12-8M-12 0Q0 10 12 0Q1 16-12 0',b)+l('M0 13V47',black,2.1));
      const head=p('M0-9L-36-24-21-23-34-37-4-21-5-31 8-19Z',gold)+
        p('M-5-19L10-12 21-9 33-9 34 2 19 4 6 2 20 13 34 11 28 18 3 19-15 4-24-16Z','#c92521')+
        p('M18 1H28L24 8ZM-4 13L-8 25-11 12Z',cream)+d(6,-6,7,gold)+d(8,-6,4,ink)+d(9,-7,1,cream)+
        l('M27-6Q54-31 63-10T80-9M25 0Q45-4 49 12T71 23',gold,1.6);
      mid=at(0,49,1,act('row',13,r(6,i=>at(-71+i*16,0,1,
        act('bob',1.82,at(0,Math.round(9*Math.sin(i)),1,segment),i*.51)))+
        at(24,0,1,act('bob',1.82,head,3.08)),7));
      close=spectators(10,black)+l('M-102 94H104',b,.73);
      drift(d(0,0,2,gold),'float');
      break;
    }
