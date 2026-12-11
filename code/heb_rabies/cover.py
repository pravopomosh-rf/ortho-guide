import sys; sys.argv=['x','none']
from comp import *
c=BG.copy()
paste_center(c,text_img('ננשכתם או נשרטתם?',108,INK),W/2,290)
paste_center(c,text_img('לא דוחים למחר',120,RED),W/2,460)
paste_center(c,emoji('🐕',340),W/2+190,950)
paste_center(c,virus(360),W/2-230,930)
b=rrect(900,150,75,GREEN); paste_center(b,text_img('שוטפים במים וסבון ופונים מיד',56,WHITE),450,75)
paste_center(c,shadowed(b),W/2,1640)
c.convert('RGB').save('cover_he.jpg',quality=92); print('ok')
