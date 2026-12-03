import sys
from PIL import Image,ImageDraw,ImageFilter
im=Image.open(sys.argv[1]).convert('RGBA')
pts=[tuple(map(int,p.split(','))) for p in sys.argv[3:]]
glow=Image.new('RGBA',im.size,(0,0,0,0));g=ImageDraw.Draw(glow)
for x,y in pts: g.ellipse([x-30,y-30,x+30,y+30],fill=(255,110,40,150))
glow=glow.filter(ImageFilter.GaussianBlur(12))
core=Image.new('RGBA',im.size,(0,0,0,0));c=ImageDraw.Draw(core)
for x,y in pts: c.ellipse([x-13,y-13,x+13,y+13],fill=(235,60,30,235))
core=core.filter(ImageFilter.GaussianBlur(2))
out=Image.alpha_composite(Image.alpha_composite(im,glow),core).convert('RGB');out.save(sys.argv[2],quality=93)
