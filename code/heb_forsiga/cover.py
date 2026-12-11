import sys; sys.argv=['x','none']
from comp import *
from art import pill, FX, JD
c=BG.copy()
paste_center(c,text_img("פורסיגה או ג'ארדיאנס",104,INK),W/2,300)
paste_center(c,text_img('מה באמת ההבדל?',120,RED),W/2,470)
paste_center(c,shadowed(pill(FX,'פורסיגה',w=340,h=160)),W/2+250,960)
paste_center(c,shadowed(pill(JD,"ג'ארדיאנס",w=340,h=160)),W/2-250,960)
paste_center(c,text_img('≠',150,INK),W/2,925)
b=rrect(900,150,75,GREEN); paste_center(b,text_img('סוכר, לב וכליות',62,WHITE),450,75)
paste_center(c,shadowed(b),W/2,1640)
c.convert('RGB').save('cover_he.jpg',quality=92); print('ok')
