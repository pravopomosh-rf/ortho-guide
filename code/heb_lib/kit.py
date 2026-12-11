import os, sys, math, subprocess
from PIL import Image, ImageDraw, ImageFont, ImageFilter
W,H=1080,1920; FPS=30
FONT='/home/user/heb/fonts/Rubik.ttf'
INK=(16,48,63); GREEN=(47,168,79); RED=(229,72,77); CORAL=(240,138,36); WHITE=(255,255,255)
_fc={}
def font(size,w='Black'):
    k=(size,w)
    if k not in _fc:
        f=ImageFont.truetype(FONT,size,layout_engine=ImageFont.Layout.RAQM); f.set_variation_by_name(w); _fc[k]=f
    return _fc[k]
def clamp(x,a=0,b=1): return max(a,min(b,x))
def ease(t): t=clamp(t); return 4*t*t*t if t<0.5 else 1-((-2*t+2)**3)/2
def eout(t): t=clamp(t); return 1-(1-t)**3
def bout(t,s=1.8): t=clamp(t)-1; return t*t*((s+1)*t+s)+1

# ---------- background ----------
def make_bg():
    bg=Image.new('RGB',(W,H))
    top=(246,251,253); bot=(226,241,247)
    d=ImageDraw.Draw(bg)
    for y in range(H):
        u=y/(H-1); d.line([(0,y),(W,y)],fill=tuple(int(top[i]+(bot[i]-top[i])*u) for i in range(3)))
    for y in range(30,H,48):
        for x in range(30,W,48):
            d.ellipse([x-2,y-2,x+2,y+2],fill=(205,226,234))
    return bg.convert('RGBA')
BG=make_bg()

# ---------- text helpers ----------
def text_img(s,size,color,w='Black',stroke=0,stroke_color=WHITE):
    f=font(size,w)
    bb=f.getbbox(s,direction='rtl',features=['kern'],stroke_width=stroke)
    im=Image.new('RGBA',(bb[2]-bb[0]+8,bb[3]-bb[1]+8),(0,0,0,0))
    ImageDraw.Draw(im).text((4-bb[0],4-bb[1]),s,font=f,fill=color,direction='rtl',stroke_width=stroke,stroke_fill=stroke_color)
    return im
def paste_center(dst,im,cx,cy,alpha=1.0,scale=1.0):
    if alpha<=0.003 or scale<=0.01: return
    if scale!=1.0:
        im=im.resize((max(1,int(im.width*scale)),max(1,int(im.height*scale))),Image.LANCZOS)
    if alpha<1:
        a=im.getchannel('A').point(lambda v:int(v*alpha)); im=im.copy(); im.putalpha(a)
    dst.alpha_composite(im,(int(cx-im.width/2),int(cy-im.height/2)))
def shadowed(im,r=18,off=10,op=60):
    pad=r*2+off
    out=Image.new('RGBA',(im.width+pad*2,im.height+pad*2),(0,0,0,0))
    sh=Image.new('RGBA',out.size,(0,0,0,0))
    a=im.getchannel('A').point(lambda v:int(v*op/255))
    blk=Image.new('RGBA',im.size,(16,48,63,0)); blk.putalpha(a)
    sh.alpha_composite(blk,(pad,pad+off)); sh=sh.filter(ImageFilter.GaussianBlur(r))
    out.alpha_composite(sh); out.alpha_composite(im,(pad,pad)); return out
def rrect(w,h,r,fill,outline=None,ow=0):
    im=Image.new('RGBA',(w,h),(0,0,0,0)); ImageDraw.Draw(im).rounded_rectangle([0,0,w-1,h-1],r,fill=fill,outline=outline,width=ow); return im
def badge(kind,d=96):
    im=Image.new('RGBA',(d,d),(0,0,0,0)); g=ImageDraw.Draw(im)
    col=GREEN if kind=='ok' else RED
    g.ellipse([0,0,d-1,d-1],fill=col)
    lw=max(6,d//9)
    if kind=='ok': g.line([(d*0.27,d*0.53),(d*0.44,d*0.70),(d*0.75,d*0.34)],fill=WHITE,width=lw,joint='curve')
    else:
        g.line([(d*0.32,d*0.32),(d*0.68,d*0.68)],fill=WHITE,width=lw); g.line([(d*0.68,d*0.32),(d*0.32,d*0.68)],fill=WHITE,width=lw)
    return im
def chip(label,kind=None,size=58,pad=34,bg=WHITE,fg=INK):
    t=text_img(label,size,fg)
    bd=badge(kind,int(size*1.25)) if kind else None
    w=t.width+pad*2+(bd.width+18 if bd else 0); h=max(t.height,bd.height if bd else 0)+pad
    im=rrect(w,h,h//2,bg)
    # RTL: badge on the right
    x=pad
    im.alpha_composite(t,(x,(h-t.height)//2))
    if bd: im.alpha_composite(bd,(w-pad//2-bd.width,(h-bd.height)//2))
    return shadowed(im,r=14,off=8,op=55)

# ---------- 3D layers ----------
_cache={}
_masks={}
def edge_mask(w,h,f=0.10):
    k=(w,h)
    if k not in _masks:
        m=Image.new('L',(w,h),0); g=ImageDraw.Draw(m)
        fx,fy=int(w*f),int(h*f)
        m2=Image.new('L',(w,h),0); ImageDraw.Draw(m2).rectangle([fx,fy,w-fx,h-fy],fill=255)
        _masks[k]=m2.filter(ImageFilter.GaussianBlur(min(fx,fy)*0.6))
    return _masks[k]
def soften(im):
    r,g,b,a=im.split()
    # shadow pixels: partial alpha -> lighten shadows
    a2=a.point(lambda v: int(v*(0.5+0.5*(v/255.0)**6)))
    from PIL import ImageChops
    a2=ImageChops.multiply(a2,edge_mask(*im.size))
    im=Image.merge('RGBA',(r,g,b,a2)); return im
def words_timed(a,b,s):
    ws=s.split(' '); L=sum(len(w)+1 for w in ws); t=a; out=[]
    for w in ws:
        d=(b-a)*(len(w)+1)/L; out.append((t,t+d,w)); t+=d
    return out
CAP_Y=1500
def captions(fr,t,CH):
    act=[c for c in CH if c[0]-0.12<=t<=c[1]+0.25]
    for (a,b,s) in act[-1:]:  # later caption wins when windows overlap
        if True:
            hold=min(1,(t-a+0.12)/0.15)*min(1,(b+0.25-t)/0.15)
            ws=words_timed(a,b,s)
            # build line image with per-word color
            f=font(60,'Black'); parts=[]
            for (wa,wb,w) in ws:
                on=t>=wa
                col=INK if on else (16,48,63,90)
                parts.append(text_img(w,60,col if on else (120,145,155)))
            gap=18; tw=sum(p.width for p in parts)+gap*(len(parts)-1); th=max(p.height for p in parts)
            line=Image.new('RGBA',(tw+60,th+34),(0,0,0,0))
            line.alpha_composite(rrect(tw+60,th+34,(th+34)//2,(255,255,255,235)))
            x=tw+30  # RTL: first word at right
            for p,(wa,wb,w) in zip(parts,ws):
                x-=p.width
                y=17+(th-p.height)//2
                if wa<=t<wb:  # active word highlight underline
                    ImageDraw.Draw(line).rounded_rectangle([x-6,y-2,x+p.width+6,y+p.height+4],12,fill=(255,224,130,255))
                line.alpha_composite(p,(x,y)); x-=gap
            line=shadowed(line,r=12,off=6,op=40)
            if line.width>W-70: line=line.resize((W-70,int(line.height*(W-70)/line.width)),Image.LANCZOS)
            paste_center(fr,line,W/2,CAP_Y,alpha=hold)
            break

# ---------- headlines / overlays ----------
def head(fr,t,t0,t1,lines,y=255,size=92):
    if not (t0<=t<=t1): return
    out=clamp((t1-t)/0.25)
    for k,(s,col) in enumerate(lines):
        tk=t-t0-0.12*k
        if tk<0: continue
        im=text_img(s,size if k==0 else int(size*0.78),col,stroke=0)
        paste_center(fr,im,W/2,y+k*int(size*1.12)+30*(1-eout(tk/0.4)),alpha=eout(tk/0.35)*out)
def popchip(fr,t,t0,t1,img,cx,cy):
    if not (t0<=t<=t1): return
    s=bout((t-t0)/0.35); a=clamp((t-t0)/0.12)*clamp((t1-t)/0.2)
    paste_center(fr,img,cx,cy,alpha=a,scale=s)

CHIPS={}
def C(k,*a,**kw):
    if k not in CHIPS: CHIPS[k]=chip(*a,**kw)
    return CHIPS[k]

def card(w,h,fill=WHITE): return shadowed(rrect(w,h,44,fill),r=22,off=12,op=50)

# ---------- emoji (Noto Color Emoji, OFL) ----------
_EF=None; _ec={}
def emoji(ch,size=220):
    global _EF
    k=(ch,size)
    if k in _ec: return _ec[k]
    if _EF is None: _EF=ImageFont.truetype('/usr/share/fonts/truetype/noto/NotoColorEmoji.ttf',109)
    im=Image.new('RGBA',(160,160),(0,0,0,0)); ImageDraw.Draw(im).text((8,8),ch,font=_EF,embedded_color=True)
    im=im.crop(im.getbbox()); s=size/max(im.size)
    im=im.resize((max(1,int(im.width*s)),max(1,int(im.height*s))),Image.LANCZOS)
    _ec[k]=im; return im
def emoji_card(ch,label,kind=None,size=170,w=300,h=330,fill=WHITE):
    c=rrect(w,h,48,fill); e=emoji(ch,size)
    c.alpha_composite(e,((w-e.width)//2,30+(size-e.height)//2))
    t=text_img(label,50,INK)
    if t.width>w-24: t=t.resize((w-24,int(t.height*(w-24)/t.width)),Image.LANCZOS)
    c.alpha_composite(t,((w-t.width)//2,h-t.height-30))
    if kind:
        b=badge(kind,84); c2=Image.new('RGBA',(w+30,h+30),(0,0,0,0)); c2.alpha_composite(c,(0,30)); c2.alpha_composite(b,(w+30-b.width,0)); c=c2
    return shadowed(c,r=16,off=9,op=50)
def render_video(render_frame,DUR,out):
    n=int(DUR*FPS)
    p=subprocess.Popen(['ffmpeg','-y','-loglevel','error','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r',str(FPS),'-i','-',
        '-c:v','libx264','-preset','medium','-crf','18','-pix_fmt','yuv420p',out],stdin=subprocess.PIPE)
    for i in range(n):
        p.stdin.write(render_frame(i/FPS).convert('RGB').tobytes())
        if i%150==0: print('frame',i,flush=True)
    p.stdin.close(); p.wait()
def main(render_frame,DUR):
    mode=sys.argv[1]
    if mode=='stills':
        os.makedirs('stills',exist_ok=True)
        for s in sys.argv[2].split(','):
            render_frame(float(s)).convert('RGB').save(f'stills/{s}.jpg',quality=88)
    elif mode=='video': render_video(render_frame,DUR,sys.argv[2])
def icon_bookmark(d=200,col=INK):
    im=Image.new('RGBA',(d,d),(0,0,0,0)); g=ImageDraw.Draw(im)
    g.polygon([(d*0.25,d*0.12),(d*0.75,d*0.12),(d*0.75,d*0.9),(d*0.5,d*0.68),(d*0.25,d*0.9)],fill=col)
    return im
def icon_send(d=200,col=INK):
    im=Image.new('RGBA',(d,d),(0,0,0,0)); g=ImageDraw.Draw(im)
    g.polygon([(d*0.1,d*0.45),(d*0.9,d*0.12),(d*0.6,d*0.9),(d*0.47,d*0.55)],fill=col)
    g.line([(d*0.47,d*0.55),(d*0.9,d*0.12)],fill=WHITE,width=int(d*0.05))
    return im
def scene_cta(fr,t,a0,lines,t2):
    if t<a0: return
    c=Image.new('RGBA',(W,H),(0,0,0,0))
    paste_center(c,shadowed(rrect(260,260,70,WHITE)),W/2+170,720,scale=bout((t-a0-0.1)/0.4))
    paste_center(c,icon_bookmark(150,GREEN),W/2+170,712,scale=bout((t-a0-0.15)/0.4))
    paste_center(c,shadowed(rrect(260,260,70,WHITE)),W/2-170,720,scale=bout((t-t2)/0.4))
    paste_center(c,icon_send(150,CORAL),W/2-170,712,scale=bout((t-t2-0.05)/0.4))
    for k,(s,sz,tk) in enumerate(lines):
        paste_center(c,text_img(s,sz,INK),W/2,1000+k*115,alpha=eout((t-tk)/0.3))
    fr.alpha_composite(c)
def fade_window(t,a,b,fi=0.3,fo=0.3): return clamp((t-a)/fi)*clamp((b-t)/fo)
