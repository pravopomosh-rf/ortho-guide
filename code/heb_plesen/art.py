import math, random
from PIL import Image, ImageDraw, ImageFilter, ImageChops
import numpy as np
SS=2  # supersample

def _noise(w,h,scale,seed):
    rng=np.random.default_rng(seed); s=rng.random((max(2,h//scale+2),max(2,w//scale+2))).astype(np.float32)
    im=Image.fromarray((s*255).astype(np.uint8)).resize((w,h),Image.BICUBIC); return np.asarray(im).astype(np.float32)/255

def slice_mask(w,h):
    """bread slice silhouette (front view): rounded 'mushroom' top"""
    m=Image.new('L',(w*SS,h*SS),0); g=ImageDraw.Draw(m)
    W2,H2=w*SS,h*SS
    g.rounded_rectangle([W2*0.08,H2*0.30,W2*0.92,H2*0.98],int(W2*0.08),fill=255)
    g.ellipse([0,0,W2*0.55,H2*0.52],fill=255); g.ellipse([W2*0.45,0,W2,H2*0.52],fill=255)
    g.rectangle([W2*0.2,H2*0.2,W2*0.8,H2*0.5],fill=255)
    return m.resize((w,h),Image.LANCZOS)

def bread_slice(w=720,h=760,seed=3):
    m=slice_mask(w,h)
    inner=m.filter(ImageFilter.MinFilter(41)).filter(ImageFilter.GaussianBlur(6))
    n1=_noise(w,h,6,seed); n2=_noise(w,h,2,seed+1)
    crumb=np.zeros((h,w,3),np.float32)
    base=np.array([238,214,170],np.float32); dark=np.array([214,180,128],np.float32)
    t=(0.6*n1+0.4*n2)[...,None]; crumb=base*(1-t*0.55)+dark*(t*0.55)
    # pores
    rng=random.Random(seed); pim=Image.new('L',(w,h),0); pg=ImageDraw.Draw(pim)
    for _ in range(420):
        x=rng.uniform(0,w); y=rng.uniform(0,h); r=rng.uniform(2,9)
        pg.ellipse([x-r,y-r*0.7,x+r,y+r*0.7],fill=rng.randint(60,150))
    pores=np.asarray(pim.filter(ImageFilter.GaussianBlur(1.2))).astype(np.float32)[...,None]/255
    crumb=crumb*(1-pores*0.35)
    crust=np.array([176,104,44],np.float32)*(0.85+0.3*n1[...,None])
    ia=(np.asarray(inner).astype(np.float32)/255)[...,None]
    rgb=crust*(1-ia)+crumb*ia
    # soft top light
    yy=np.linspace(1.08,0.9,h)[:,None,None]; rgb=np.clip(rgb*yy,0,255)
    im=Image.fromarray(rgb.astype(np.uint8)).convert('RGBA'); im.putalpha(m); return im

def mold_spot(d=300,seed=7,grow=1.0):
    """fuzzy green-grey mold colony, top view, grow 0..1"""
    S=d*SS; im=Image.new('RGBA',(S,S),(0,0,0,0)); g=ImageDraw.Draw(im); rng=random.Random(seed)
    R=S*0.36*grow
    if R<2: return Image.new('RGBA',(d,d),(0,0,0,0))
    for k in range(260):
        a=rng.uniform(0,2*math.pi); rr=R*math.sqrt(rng.random())*0.9; r=rng.uniform(0.04,0.11)*S*grow
        x=S/2+math.cos(a)*rr; y=S/2+math.sin(a)*rr
        c=rng.choice([(92,140,84),(118,160,98),(70,112,74),(150,178,120),(210,220,200),(60,96,70)])
        g.ellipse([x-r,y-r,x+r,y+r],fill=c+(rng.randint(120,220),))
    im=im.filter(ImageFilter.GaussianBlur(S*0.012))
    # fuzzy white rim
    rim=Image.new('RGBA',(S,S),(0,0,0,0)); rg=ImageDraw.Draw(rim)
    for k in range(500):
        a=rng.uniform(0,2*math.pi); rr=R*rng.uniform(0.85,1.05); r=rng.uniform(0.008,0.02)*S
        x=S/2+math.cos(a)*rr; y=S/2+math.sin(a)*rr; rg.ellipse([x-r,y-r,x+r,y+r],fill=(235,240,230,150))
    im.alpha_composite(rim.filter(ImageFilter.GaussianBlur(S*0.004)))
    # spores dots
    for k in range(160):
        a=rng.uniform(0,2*math.pi); rr=R*0.8*math.sqrt(rng.random()); r=rng.uniform(0.004,0.009)*S
        x=S/2+math.cos(a)*rr; y=S/2+math.sin(a)*rr; g2=ImageDraw.Draw(im); g2.ellipse([x-r,y-r,x+r,y+r],fill=(40,70,50,230))
    return im.resize((d,d),Image.LANCZOS)

class Hyphae:
    """branching threads growing downward from a colony; segments carry birth time 0..1"""
    def __init__(self,x0,y0,width,depth,seed=11,n_roots=16,spread=1.0):
        rng=random.Random(seed); self.segs=[]
        def grow(x,y,ang,length,t0,lvl):
            steps=int(length/14)
            for i in range(steps):
                ang+=rng.uniform(-0.28,0.28); ang=max(math.pi*0.15,min(math.pi*0.85,ang))
                nx=x+math.cos(ang)*14; ny=y+math.sin(ang)*14
                t1=t0+(1.0/steps)*0.55*(length/depth)
                self.segs.append((x,y,nx,ny,t0,lvl)); x,y,t0=nx,ny,t1
                if lvl<3 and rng.random()<0.07: grow(x,y,ang+rng.choice([-1,1])*rng.uniform(0.4,0.9),length*rng.uniform(0.3,0.55),t0,lvl+1)
                if ny>y0+depth: break
        for k in range(n_roots):
            x=x0+rng.uniform(-width/2,width/2)*spread; ang=math.pi/2+rng.uniform(-0.5,0.5)
            grow(x,y0,ang,depth*rng.uniform(0.6,1.0),rng.uniform(0,0.15),0)
    def draw(self,dst,t,col=(52,110,70),alpha=255,off=(0,0)):
        g=ImageDraw.Draw(dst)
        for (x,y,nx,ny,t0,lvl) in self.segs:
            if t0<=t:
                wdt=max(1,4-lvl)
                g.line([(x+off[0],y+off[1]),(nx+off[0],ny+off[1])],fill=col+(alpha,),width=wdt)

def bread_side(w=900,h=620,seed=5):
    """cross-section block of bread (side cut): crust top + crumb"""
    im=Image.new('RGBA',(w,h),(0,0,0,0))
    n1=_noise(w,h,7,seed); n2=_noise(w,h,2,seed+2)
    base=np.array([240,218,176],np.float32); dark=np.array([212,178,128],np.float32)
    t=(0.6*n1+0.4*n2)[...,None]; rgb=base*(1-t*0.5)+dark*(t*0.5)
    rng=random.Random(seed); pim=Image.new('L',(w,h),0); pg=ImageDraw.Draw(pim)
    for _ in range(700):
        x=rng.uniform(0,w); y=rng.uniform(0,h); r=rng.uniform(2,10)
        pg.ellipse([x-r,y-r*0.7,x+r,y+r*0.7],fill=rng.randint(60,150))
    pores=np.asarray(pim.filter(ImageFilter.GaussianBlur(1.2))).astype(np.float32)[...,None]/255
    rgb=rgb*(1-pores*0.3)
    crust=int(h*0.07); rgb[:crust]=np.array([176,104,44])*(0.85+0.3*n1[:crust,...,None])
    m=Image.new('L',(w*SS,h*SS),0); ImageDraw.Draw(m).rounded_rectangle([0,0,w*SS-1,h*SS-1],40*SS,fill=255)
    out=Image.fromarray(np.clip(rgb,0,255).astype(np.uint8)).convert('RGBA'); out.putalpha(m.resize((w,h),Image.LANCZOS)); return out

def mold_dome(w=360,h=200,seed=9):
    """side view fuzzy colony sitting on surface"""
    S=SS; im=Image.new('RGBA',(w*S,h*S),(0,0,0,0)); g=ImageDraw.Draw(im); rng=random.Random(seed)
    for k in range(320):
        x=rng.uniform(0.05,0.95)*w*S; prof=math.sin(math.pi*x/(w*S)); y=h*S-rng.uniform(0,prof)*h*S*0.62
        r=rng.uniform(6,16)*S
        c=rng.choice([(92,140,84),(118,160,98),(70,112,74),(150,178,120),(220,228,210)])
        g.ellipse([x-r,y-r,x+r,y+r],fill=c+(200,))
    im=im.filter(ImageFilter.GaussianBlur(2*S))
    for k in range(120):
        x=rng.uniform(0.1,0.9)*w*S; prof=math.sin(math.pi*x/(w*S)); y=h*S-prof*h*S*0.62*rng.uniform(0.6,1.0)
        g2=ImageDraw.Draw(im); g2.line([(x,y),(x,y-rng.uniform(8,22)*S)],fill=(230,235,225,180),width=S)
        g2.ellipse([x-3*S,y-24*S,x+3*S,y-18*S],fill=(50,80,60,230))
    return im.resize((w,h),Image.LANCZOS)
