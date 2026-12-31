    case 'presidents': {
      sky=gradientSky('#22344e','#c07b76','#ffcc90',ink);
      above=sun(-4,49,40)+clouds(.17)+flock(182,29);
      far=fade(.58,city('low'))+plane(79,40,1,129,save('trees',grove(0,0,.61)));
      ground=water(80,a,cream);
      mid=land('capitol',0,81,1.15)+rect(-113,78,226,3,ink)+boxes(22,-107,79,10,5,1,cream);
      const flag=save('flag',p('M0 0Q10-5 20 0T40 0V21Q30 26 20 21T0 21Z','#b33547')+
        l('M0 4Q10-1 20 4T40 4M0 11Q10 6 20 11T40 11M0 18Q10 13 20 18T40 18',cream,3)+
        p('M0 0Q10-5 18-1V11Q8 7 0 11Z','#223967')+boxes(4,2,1,4,1.7,2,cream)+boxes(3,4,5,4,1.7,2,cream));
      close=r(6,i=>at((i%2?-1:1)*(154+96*(i>>1)),98-(i>>1)*7,1-(i>>1)*.19,
        rect(-2,-69,3,70,black)+d(-.5,-71,2.5,gold)+
        at(0,-67,i%2?'-1 1':1,act('flag',4.5,flag,i))))+
        fence(89,31,black);
      break;
    }
