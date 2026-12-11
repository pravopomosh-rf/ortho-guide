import sys; sys.argv=['x','none']
from comp import *
c=BG.copy()
paste_center(c,text_img('נוטלים מטפורמין?',112,INK),W/2,290)
paste_center(c,text_img('בדקו B12',120,RED),W/2,460)
paste_center(c,pill_bottle(360,480),W/2+200,960)
b=rrect(420,420,210,(255,236,236)); paste_center(b,text_img('B12',170,RED),210,210)
paste_center(c,shadowed(b),W/2-210,930)
b=rrect(900,150,75,GREEN); paste_center(b,text_img('נימול ברגליים? לא רק סוכרת',58,WHITE),450,75)
paste_center(c,shadowed(b),W/2,1640)
c.convert('RGB').save('cover_he.jpg',quality=92); print('ok')
