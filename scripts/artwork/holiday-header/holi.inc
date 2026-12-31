    case 'holi': {
      sky=gradientSky('#491b53','#e64e78','#ffbb46',ink);
      above=sun(47,41,34)+clouds(.27);
      far=fade(.62,city('domes'))+land('palace',0,83,1.15);
      const pavilion=save('porch',rect(-35,-11,70,11,ink)+boxes(4,-32,-49,20,4,39,black)+
        p('M-43-45L-27-54Q-26-63 0-75Q27-63 27-54L43-45Z','#a82354')+
        l('M-35-49H35M-33-46H37M-13-56L-4-71M7-70L16-54',gold,1.4));
      ground=plane(84,95,1.1,116,pavilion)+floor(82,ink);
      const powder=save('powder',r(10,i=>d(i*23%36-18,i*39%27-11,7+i%6,'currentColor'))+
        p(r(30,i=>'M'+(i*19%64-32)+' '+(i*37%67-34)+'h2v2h-2Z'),'currentColor'));
      const colors=['#ff457b','#29ffd2','#ffcb4a','#ad66f5','#deff68'];
      mid=r(9,i=>at((i-4)*43,64-i%3*9,1.09+i%2*.28,
        group('color="'+colors[i%5]+'"',act('swirl',5+i%3*.95,powder,i*1.47))))+
        r(7,i=>glow((i-3)*78,91,60,53,.9,i%2?'shine':'haze'));
      close=spectators(6,black)+r(7,i=>at((i-3)*42,77,1,l('M0 17L-12-11M7 10L18-13',black,4)))+
        r(3,i=>at((i-1)*68,64,1,act('toss',7,motif,i*2)));
      drift(motif,'fall',.34);
      break;
    }
