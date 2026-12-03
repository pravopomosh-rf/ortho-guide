import sys
from PIL import Image
out,top,bot,H=sys.argv[1],sys.argv[2],sys.argv[3],int(sys.argv[4])
a=Image.open(top).convert('RGB'); b=Image.open(bot).convert('RGB')
W=a.width; im=Image.new('RGB',(W,H),'white'); im.paste(a,(0,0)); y=H-b.height; im.paste(b,(0,y)); im.save(out,quality=92); print(out,im.size)
