import sys; sys.path.insert(0,'/home/user/heb/lib')
from overlay import he_img
from PIL import Image, ImageDraw, ImageFilter
W,H=1080,1920
bg=Image.open('cf30.png').convert('RGBA').resize((W,H))
# darken top and bottom bands for text
ov=Image.new('RGBA',(W,H),(0,0,0,0)); d=ImageDraw.Draw(ov)
for y in range(H):
    a=0
    if y<470: a=255
    elif y<560: a=int(255*(1-(y-470)/90))
    if y>1320: a=int(225*((y-1320)/600)**0.8)
    d.line([(0,y),(W,y)],fill=(8,12,28,a))
c=Image.alpha_composite(bg,ov)
def pc(img,cx,cy):
    c.alpha_composite(img,(int(cx-img.width/2),int(cy-img.height/2)))
pc(he_img('סטטינים',150,(255,255,255),'Black'),W/2,250)
pc(he_img('מה הם באמת עושים בגוף?',78,(253,186,116),'Bold'),W/2,420)
# bottom pill
t=he_img('כולסטרול, פלאק ולב',58,(15,23,42),'Bold')
pw,ph=t.width+90,t.height+50
p=Image.new('RGBA',(pw,ph)); ImageDraw.Draw(p).rounded_rectangle([0,0,pw-1,ph-1],radius=ph//2,fill=(91,206,122,255))
p.alpha_composite(t,(45,25)); pc(p,W/2,1700)
c.convert('RGB').save('cover_he.jpg',quality=92); print(c.size)
