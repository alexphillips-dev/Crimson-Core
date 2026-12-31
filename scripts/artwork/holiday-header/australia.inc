    case 'australia': {
      sky=gradientSky('#041b46','#11698e','#fc8655','#039cab');
      above=fieldStars(38)+flare(-194,32,.64,2.5)+flare(202,41,.58,4.9)+clouds(.18);
      far=fade(.75,city());
      ground=water(74,'#165373','#aedfff',32,152);
      mid=land('sydney',-5,78,1.24)+sail(-228,85,.8)+sail(235,93,.55)+
        at(-75,54,1,act('glide',9,boxes(5,0,0,9,8,3,b),3,'--from:-27px;--to:34px;'));
      const ferry=p('M-40-11H38L28 0H-32Z','#073e43')+
        rect(-28,-18,56,9,'#eaaa30')+rect(-31,-20,62,2,cream)+boxes(9,-25,-17,6,4,5,black)+
        rect(-9,-26,21,7,'#eaaa30')+boxes(3,-7,-25,6,4,4,black)+rect(-12,-28,26,2,cream)+
        lamp(27,-13,.47)+p('M-32 0L-80-1-35-3ZM17 0L38-3 25 0Z',cream);
      close=at(0,93,.8,act('glide',25,act('bob',4,ferry),11,'--from:-611px;--to:611px;'));
      break;
    }
