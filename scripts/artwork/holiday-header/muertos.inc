    case 'muertos': {
      sky=gradientSky('#21093d','#721955','#da672f',ink);
      far=fade(.56,city('old'));
      const lace=save('cutouts',boxes(6,0,2,4,2,2,ink)+boxes(6,0,17,4,2,2,ink)+
        p('M11 5L14 8 19 10 14 12 11 16 8 12 3 10 8 8Z',ink)+d(11,10,2,gold));
      above=band('banners',250,0,51,l('M0 0Q125 38 250 0',black,2)+r(9,i=>
        at(5+i*27,Math.floor(18*Math.sin(i*.39)),1,p('M0 0H22V19L11 24 0 20Z',[a,b,'#4eceaa','#ae49ec'][i%4])+lace)));
      ground=floor(77,ink)+p('M-143 100V84H-101V72H-51V58H51V72H101V84H143V100Z',black)+
        l('M-139 86H139M-98 73H98M-50 59H50',a,1.6);
      mid=glow(0,46,75,58,.95,'haze')+scene(emblem,0,42,1.03)+
        r(6,i=>at((i%2?1:-1)*(53+(i>>1)*31),i<4?72:83,1+i%3*.25,
          candle+flame(0,-22,.36)));
      const marigold=save('marigold',motif);
      close=r(19,i=>at(i*16-144,84+i%3*3,.65+i%2*.31,marigold))+
        plane(81,47,1.45,174,save('shrine',candle+at(0,-24,.4,motif)));
      drift(motif,'float',.25);
      break;
    }
