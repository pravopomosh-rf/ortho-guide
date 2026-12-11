import sys; sys.argv=['x','none']
from comp import *
c=BG.copy()
cv=cross(1.0)  # cross-section with full hyphae
cv=cv.resize((int(cv.width*1.05),int(cv.height*1.05)),Image.LANCZOS)
c.alpha_composite(cv,(int(W/2-cv.width/2),560))
paste_center(c,text_img('עובש על הלחם',150,INK),W/2,280)
paste_center(c,text_img('מגרדים ואוכלים?',104,RED),W/2,440)
b=rrect(900,150,75,GREEN); paste_center(b,text_img('מה שלא רואים',78,WHITE),450,75)
paste_center(c,shadowed(b),W/2,1640)
c.convert('RGB').save('cover_he.jpg',quality=92); print('ok')
