import sys
from PIL import Image
# usage: stitchn.py out H file1:y1 file2:y2 ...
out=sys.argv[1]; H=int(sys.argv[2]); parts=[a.rsplit(':',1) for a in sys.argv[3:]]
ims=[(Image.open(f).convert('RGB'),int(y)) for f,y in parts]
W=ims[0][0].width; o=Image.new('RGB',(W,H),'white')
for im,y in ims: o.paste(im,(0,y))
o.save(out,quality=92); print(out,o.size)
