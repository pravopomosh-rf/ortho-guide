import sys; sys.argv=['x','none']
from comp import *
c=BG.copy()
g=load3d('hero',100)
if g:
    gw=1000; gi=g.resize((gw,gw)); c.alpha_composite(gi,(40,560))
paste_center(c,text_img('ענב שלם',170,INK),W/2,300)
paste_center(c,text_img('סכנת חנק לילדים',104,RED),W/2,470)
b=rrect(820,150,75,GREEN); paste_center(b,text_img('איך חותכים נכון',78,WHITE),410,75)
paste_center(c,shadowed(b),W/2,1620)
c.convert('RGB').save('cover_he.jpg',quality=92); print('ok')
