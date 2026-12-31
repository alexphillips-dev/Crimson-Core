    case 'anzac': {
      // Silent bugler at first light, framed by gum leaves.
      sky=gradientSky('#0c1730','#384673','#87739a','#f19058','#ffc988');
      above=sun(-57,67,38)+clouds(.34)+fieldStars(33)+flock(103,25,.69);
      far=fade(.68,ridge(63,93,15,2,ink));
      ground=water(70,'#654663',gold,-60,125)+
        p('M-3000 52H-332L-288 38-128 68-214 73-275 80-102 91-165 100H-3000ZM3000 37H305L187 55 135 74 267 79 182 100H3000Z',ink);
      const eucalyptus=save('gum',p('M-22 0L-8-39-24-67-63-83-36-81-49-102-36-101-20-70-6-57-11-91 3-117 5-82 9-63 25-83 54-92 31-76 8-41 1-18 4 0Z',black)+
        l('M-12-12L-4-40-15-61M-3-46L-5-79M14-61L30-83',a,.8)+
        r(4,i=>leaves(-49+i*30,-81-i%2*11,1.18,black))+
        r(13,i=>at(-52+i*8,-85-i%4*3,.65+i%3*.22,rot(i%3*18-16,p('M0 0Q7 9-5 28Q-1 13-4-2Z',black)))));
      mid=plane(101,137,1.26,173,eucalyptus)+
        p('M-158 99L-84 79H7V74H22V69H29L33 17H42L46 69H53V74H65V80H91L162 99Z',black)+
        l('M34 19L30 68H45M22 69H53M7 75H65M-82 80H90',gold,.83)+
        at(37,60,1,spin(8,at(0,-8,.36,poppy)))+
        at(-38,79,1,p('M-8 0L-6-27-8-38-6-48H5L11-27 8-18 10 0H5L1-20-4 0Z',black)+
          d(0,-51,6,black)+p('M-15-55L-7-56-5-62H5L7-57 14-59 9-53H-13Z',black)+
          l('M-5-42L16-40 15-50 5-50',black,4)+l('M8-50H33M15-49Q16-42 24-44T27-49',gold,1.5)+
          p('M23-50L35-57V-45Z',gold));
      const sprig=save('sprig',l('M0 0Q-7-10 0-16','#174038',2)+at(0,-16,.6,poppy)+
        p('M0 0L-12-7-6-7-3-4 1-12 4-9Z','#2a5d4c'));
      close=plane(102,37,1.31,86,sprig)+flame(37,93,.24)+l('M18 94H56',gold,2)+
        at(-94,101,1.54,act('sway',9,sprig));
      break;
    }
