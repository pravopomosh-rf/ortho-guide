import sys
from PIL import Image,ImageFilter
im=Image.open(sys.argv[1]).convert('RGB'); W,H=im.size
NH=round(W*16/9); top=NH-H
bg=im.crop((0,0,W,min(420,H))).resize((W,top+200)).filter(ImageFilter.GaussianBlur(6))
out=Image.new('RGB',(W,NH)); out.paste(bg,(0,0))
mask=Image.new('L',(W,H),255)
for y in range(120): 
  for_x=None
from PIL import ImageDraw
d=ImageDraw.Draw(mask)
for y in range(120): d.line([(0,y),(W,y)],fill=int(255*y/120))
out.paste(im,(0,top),mask); out.save(sys.argv[2],quality=93); print(out.size)
