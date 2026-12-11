import sys,math,random
sys.path.insert(0,'/home/user/heb/lib')
from kit import *
BLUE=(52,120,200); FX=(40,110,210); JD=(30,150,100); GLU=(245,190,40)
VES=(214,86,86); TUB=(250,226,150)
def nephron(t,block=0.0,w=900,h=980):
    """Schematic: blood vessel (red, left->right top), glomerulus ball, tubule (yellow) going down to urine.
    glucose dots: filtered into tubule; most return to vessel via SGLT2 gate unless blocked.
    block 0..1 = fraction of SGLT2 blocked."""
    im=Image.new('RGBA',(w,h),(0,0,0,0)); g=ImageDraw.Draw(im)
    # vessel along the top-right then down the right side (peritubular)
    g.rounded_rectangle([40,90,w-40,170],radius=40,fill=VES)
    g.rounded_rectangle([w-200,90,w-120,h-120],radius=40,fill=VES)
    # glomerulus
    gx,gy=210,300
    for k in range(14):
        an=k/14*2*math.pi; r=62
        g.ellipse([gx+math.cos(an)*r-34,gy+math.sin(an)*r-34,gx+math.cos(an)*r+34,gy+math.sin(an)*r+34],fill=(200,70,80),outline=(170,50,60),width=3)
    g.line([(gx,170),(gx,240)],fill=VES,width=40)
    # capsule
    g.ellipse([gx-130,gy-130,gx+130,gy+130],outline=(230,190,90),width=14)
    # tubule down then to urine
    pts=[(gx+120,gy+40),(430,420),(470,560),(470,760),(470,h-60)]
    g.line(pts,fill=TUB,width=110,joint='curve')
    g.line(pts,fill=(255,240,200),width=70,joint='curve')
    # SGLT2 gates on tubule wall facing vessel (right side of tubule at x~525)
    for i,yy in enumerate((560,660,760)):
        col=(120,120,130) if block>0.5 else (70,160,230)
        g.rounded_rectangle([515,yy-34,560,yy+34],radius=12,fill=col)
        if block>0.05:
            a=int(255*clamp(block))
            g.line([(500,yy-40),(575,yy+40)],fill=(220,40,40,a),width=12)
            g.line([(500,yy+40),(575,yy-40)],fill=(220,40,40,a),width=12)
    # glucose dots
    rnd=random.Random(3)
    for i in range(18):
        ph=(t*0.45+i/18)%1.0
        back = (i%5!=0) and rnd.random()>block*0.95 if True else False
        rnd2=random.Random(i)
        back = rnd2.random()>block*0.9 and i%6!=0
        if ph<0.25:   # through glomerulus into capsule
            q=ph/0.25; x=gx+(q*120); y=gy-20+math.sin(i)*30+q*60
        elif ph<0.55: # down tubule
            q=(ph-0.25)/0.30; x=430+q*40; y=420+q*240
        else:
            q=(ph-0.55)/0.45
            if back: x=470+q*(w-160-470); y=660+math.sin(i*1.7)*90-q*40
            else: x=470+math.sin(i)*12; y=660+q*(h-60-660)
        g.ellipse([x-13,y-13,x+13,y+13],fill=GLU,outline=(200,140,10),width=3)
    return im
def pill(col,label,w=330,h=150):
    im=Image.new('RGBA',(w,h+80),(0,0,0,0)); g=ImageDraw.Draw(im)
    g.rounded_rectangle([0,0,w,h],radius=h//2,fill=col)
    g.rounded_rectangle([w//2,0,w,h],radius=h//2,fill=WHITE)
    g.rectangle([w//2,0,w//2+h//2,h],fill=WHITE)
    g.ellipse([18,18,70,50],fill=(255,255,255,120))
    tx=text_img(label,54,INK); im.alpha_composite(tx,(w//2-tx.width//2,h+12))
    return shadowed(im)
