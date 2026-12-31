    case 'lanterns': {
      sky=gradientSky('#120e32','#51235a','#e34b32',ink);
      above=sun(110,25,17,true)+fieldStars(58);
      far=mountain()+fade(.91,land('pagoda',-173,80,.73)+land('pagoda',188,80,.96))+
        fade(.8,plane(81,114,1,311,save('garden',grove(0,0))));
      ground=water(79,'#a34168',gold)+glow(0,84,86,14);
      const paper=save('paper',glow(0,0,26,23)+motif);
      const sill=save('pillar',rect(-4,-68,8,68,black)+rect(-7,-66,14,4,b)+rect(-8,-7,16,7,'#bc2629'));
      mid=at(0,84,1,at(-55,0,1,sill)+at(55,0,1,sill)+
        p('M-82-78Q0-64 82-78L70-67Q0-55-70-67Z',ink)+l('M-67-65H67M-67-57H67','#b12022',3))+
        at(0,18,1,act('sway',4,at(0,33,.83,emblem)+glow(0,34,55,40)))+
        r(2,i=>at((i?-1:1)*39,25,1,act('sway',4+i,l('M0 0V13',a)+at(0,21,1,paper),i*2)));
      for (let i=0;i<6;i++) mid+=at(i%2?53:-53,46,1,act('glide',14+i,
        r(7,j=>at((i%2?1:-1)*(27+i*24+j*103),j*7%29,.49+(i+j)%4*.22,paper)),i*4,'--from:-13px;--to:20px;--up:46px;--down:-98px'));
      const lotus=save('lotus',ellipse(0,0,12,1.3,b)+p('M0 0Q-9-1-11-7L-4-4 0-10 4-4 11-7Q8-1 0 0Z',a)+lamp(0,-4,.75));
      close=at(0,0,1,act('ripples',5,r(14,i=>at(57*i-370,86+i%3*4,.62+.16*(i%4),lotus))));
      break;
    }
