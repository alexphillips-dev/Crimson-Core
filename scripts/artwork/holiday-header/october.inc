    case 'october': {
      sky=gradientSky('#552848','#d95336','#ffb259',ink);
      above=sun(-17,39,30)+flock(62,22,.87);
      const butte=save('mesa',p('M-71 0L-42-8-31-21-22-22-18-47-16-52H11L14-48 17-25 24-20 28-11 53-4 76 0Z',ink)+
        fade(.79,p('M-16-52H11L14-48 17-25 24-20 28-11 53-4 27-7 13-17 9-43 8-24 4-47Z',b))+
        fade(.45,l('M-9-48L-14-18M-29-15H11M1-39V-23M-20-7H23',a)));
      far=fade(.56,ridge(74,44,14,5,ink)+plane(71,84,.72,162,butte));
      mid=at(-115,72,.85,butte)+at(105,74,1.16,butte)+at(146,73,.68,butte)+
        p('M-3000 68H-163L-55 74-8 70 114 71 207 67H3000V100H-3000Z',ink)+
        fade(.67,p('M-148 70L-24 72Q32 72 2 76L-26 79Q-39 81 81 83L16 93H-22L42 84Q-115 82-11 76L5 74Z',b));
      const shrub=save('sage',p('M0 0L-11-11-4-8-4-15 0-9 6-18 6-6 13-10 5 0Z',black));
      close=fade(.87,ridge(94,35,10,21,black))+plane(94,67,1.4,89,shrub);
      above+=clouds(.39);
      ground=floor(75,ink);
      mid+=act('ripples',6,l('M-30 79h15M-6 76H9M10 83H50M17 87H35',gold,.94));
      const condor=p('M-42-7Q-31-1-22-3Q-5-6-2-1L3-6 7-4 3-1Q24 5 38-13L36-5 41-6 34 0 38 1Q28 9 5 5L1 13-11 10-6 4Q-21 9-33 2L-29 1-42-2-36-3Z',black);
      close+=at(19,31,.91,act('glide',21,act('bank',8,condor),9,'--from:-438px;--to:438px;'));
      break;
    }
