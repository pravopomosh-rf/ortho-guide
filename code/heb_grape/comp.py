import os, sys, math, subprocess
from PIL import Image, ImageDraw, ImageFont, ImageFilter
W,H=1080,1920; FPS=30; DUR=43.6
R3=os.environ.get('R3','/home/user/heb/grape3d/out')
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
def load3d(shot,i):
    p=f'{R3}/{shot}/{i:04d}.png'
    if not os.path.exists(p):
        # fallback: nearest existing frame
        d=f'{R3}/{shot}'
        if not os.path.isdir(d): return None
        fs=sorted(os.listdir(d))
        if not fs: return None
        p=os.path.join(d,min(fs,key=lambda n:abs(int(n[:4])-i)))
    if p in _cache: return _cache[p]
    im=Image.open(p).convert('RGBA')
    im=soften(im)
    if len(_cache)>8: _cache.clear()
    _cache[p]=im; return im
SHOTS=[  # name, global start, global end, local offset (local t = g - start + off), nframes, box
    ('hero',0.0,6.05,0.0,182,(40,470,1000,1000)),
    ('air',5.85,11.55,-0.05,168,(80,330,920,1150)),
    ('cut',11.40,23.75,0.0,366,(40,470,1000,1000)),
    ('tomato',23.65,27.75,-0.25,108,(40,470,1000,1000)),
]
XF=0.22
def layer3d(fr,t):
    for (nm,a,b,off,n,box) in SHOTS:
        if a-0.001<=t<=b:
            al=min(1,(t-a)/XF) if a>0 else 1
            al=min(al,(b-t)/XF) if b<DUR-1 and nm!='tomato' else al
            if nm=='tomato': al=min(al, clamp((27.75-t)/0.3))
            lt=t-a+off; i=int(clamp(round(lt*FPS),0,n-1))
            im=load3d(nm,i)
            if im is None: continue
            x,y,w,h=box
            sc=1+0.04*(1-eout((t-a)/0.5))
            ww,hh=int(w*sc),int(h*sc)
            im2=im.resize((ww,hh),Image.LANCZOS)
            if al<1:
                aa=im2.getchannel('A').point(lambda v,al=al:int(v*al)); im2.putalpha(aa)
            fr.alpha_composite(im2,(x-(ww-w)//2,y-(hh-h)//2))

# ---------- captions ----------
CH=[ # start,end,text
 (0.10,1.58,'ענב שלם יכול לחסום'),(1.58,3.11,'לילד קטן את דרכי הנשימה'),
 (3.75,4.34,'הוא עגול,'),(4.53,5.04,'חלק'),(5.18,5.78,'וגמיש.'),
 (6.30,7.32,'כשהוא מחליק לגרון,'),(7.59,8.92,'הוא נתקע שם כמו פקק,'),(9.23,10.56,'והאוויר לא עובר.'),
 (11.58,13.04,'לכן חוצים אותו לאורך.'),(13.50,16.10,'ככה הענב מאבד את הצורה העגולה שלו.'),
 (16.42,17.80,'משרד הבריאות ממליץ:'),(18.98,21.37,'לחצות לאורך ולחתוך לחתיכות קטנות.'),
 (21.61,22.22,'לפעוטות,'),(22.34,23.93,'לארבעה חלקים.'),
 (24.30,25.73,'אותו כלל לעגבניות שרי,'),(26.14,27.47,'וגם לילדים גדולים יותר.'),
 (28.51,29.68,'עד גיל חמש לא נותנים'),(29.68,30.66,'אגוזים, פופקורן,'),(30.79,32.85,'סוכריות וממתקי גומי.'),
 (33.02,34.61,'אוכלים רק בישיבה,'),(34.74,36.44,'ותמיד יש מבוגר ליד הילד.'),
 (37.12,39.10,'ואם ילד נחנק ולא מצליח לנשום,'),(39.10,40.64,'התקשרו מיד ל־101'),
 (41.12,42.20,'שמרו את הסרטון'),(42.20,43.45,'ושלחו להורים שאתם מכירים.'),
]
def words_timed(a,b,s):
    ws=s.split(' '); L=sum(len(w)+1 for w in ws); t=a; out=[]
    for w in ws:
        d=(b-a)*(len(w)+1)/L; out.append((t,t+d,w)); t+=d
    return out
CAP_Y=1500
def captions(fr,t):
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

def scene_list(fr,t):
    a0=27.6
    if not (a0<=t<=36.7): return
    out=clamp((36.7-t)/0.25)
    # title
    c=Image.new('RGBA',(W,H),(0,0,0,0))
    tt=text_img('עד גיל 5',104,RED); paste_center(c,tt,W/2,270+30*(1-eout((t-a0)/0.4)),alpha=eout((t-a0)/0.35))
    t2=text_img('לא נותנים:',78,INK); paste_center(c,t2,W/2,390,alpha=eout((t-a0-0.15)/0.35))
    items=[('אגוזים',29.70),('פופקורן',30.20),('סוכריות',30.82),('ממתקי גומי',31.60)]
    for i,(s,ts) in enumerate(items):
        img=C('x'+s,s,'no',size=64,pad=38)
        y=540+i*150
        popchip(c,t,ts-0.15,99,img,W/2,y)
    ok=[('אוכלים רק בישיבה',33.0),('מבוגר תמיד ליד הילד',34.75)]
    for i,(s,ts) in enumerate(ok):
        img=C('v'+s,s,'ok',size=60,pad=36,bg=(234,248,238))
        popchip(c,t,ts-0.1,99,img,W/2,1170+i*150)
    if out<1:
        a=c.getchannel('A').point(lambda v:int(v*out)); c.putalpha(a)
    fr.alpha_composite(c)

def scene_101(fr,t):
    a0=36.8
    if not (a0<=t<=41.0): return
    out=clamp((41.0-t)/0.25)
    c=Image.new('RGBA',(W,H),(0,0,0,0))
    paste_center(c,text_img('ילד נחנק',96,INK),W/2,300+30*(1-eout((t-37.1)/0.4)),alpha=eout((t-37.1)/0.35))
    paste_center(c,text_img('ולא מצליח לנשום?',80,INK),W/2,420,alpha=eout((t-37.4)/0.35))
    tc=38.6
    if t>=tc-0.2:
        s=bout((t-tc+0.2)/0.5)
        D=560
        ring=Image.new('RGBA',(D+400,D+400),(0,0,0,0)); g=ImageDraw.Draw(ring)
        for k in range(3):
            ph=((t-tc)*0.9+k/3)%1
            rr=D/2+ph*180; al=int(120*(1-ph))
            g.ellipse([ring.width/2-rr,ring.height/2-rr,ring.width/2+rr,ring.height/2+rr],outline=(229,72,77,al),width=10)
        g.ellipse([200,200,200+D,200+D],fill=RED)
        num=text_img('101',250,WHITE); ring.alpha_composite(num,(int(ring.width/2-num.width/2),int(ring.height/2-num.height/2-40)))
        mda=text_img('מד״א',70,WHITE,w='Bold'); ring.alpha_composite(mda,(int(ring.width/2-mda.width/2),int(ring.height/2+90)))
        pul=1+0.03*math.sin((t-tc)*7)
        paste_center(c,ring,W/2,960,scale=s*pul)
        paste_center(c,text_img('התקשרו מיד',92,RED),W/2,1330+20*(1-eout((t-39.1)/0.4)),alpha=eout((t-39.1)/0.3))
    if out<1:
        a=c.getchannel('A').point(lambda v:int(v*out)); c.putalpha(a)
    fr.alpha_composite(c)

def icon_bookmark(d=200,col=INK):
    im=Image.new('RGBA',(d,d),(0,0,0,0)); g=ImageDraw.Draw(im)
    g.polygon([(d*0.25,d*0.12),(d*0.75,d*0.12),(d*0.75,d*0.9),(d*0.5,d*0.68),(d*0.25,d*0.9)],fill=col)
    return im
def icon_send(d=200,col=INK):
    im=Image.new('RGBA',(d,d),(0,0,0,0)); g=ImageDraw.Draw(im)
    g.polygon([(d*0.1,d*0.45),(d*0.9,d*0.12),(d*0.6,d*0.9),(d*0.47,d*0.55)],fill=col)
    g.line([(d*0.47,d*0.55),(d*0.9,d*0.12)],fill=WHITE,width=int(d*0.05))
    return im
def scene_cta(fr,t):
    a0=41.0
    if t<a0: return
    c=Image.new('RGBA',(W,H),(0,0,0,0))
    paste_center(c,shadowed(rrect(260,260,70,WHITE)),W/2+170,720,scale=bout((t-41.1)/0.4))
    paste_center(c,icon_bookmark(150,GREEN),W/2+170,712,scale=bout((t-41.15)/0.4))
    paste_center(c,shadowed(rrect(260,260,70,WHITE)),W/2-170,720,scale=bout((t-42.2)/0.4))
    paste_center(c,icon_send(150,CORAL),W/2-170,712,scale=bout((t-42.25)/0.4))
    paste_center(c,text_img('שמרו את הסרטון',92,INK),W/2,1000,alpha=eout((t-41.15)/0.3))
    paste_center(c,text_img('ושלחו להורים',84,INK),W/2,1120,alpha=eout((t-42.2)/0.3))
    paste_center(c,text_img('שאתם מכירים',84,INK),W/2,1225,alpha=eout((t-42.5)/0.3))
    fr.alpha_composite(c)

def moh_card(fr,t):
    a,b=16.35,21.6
    if not (a<=t<=b): return
    al=eout((t-a)/0.35)*clamp((b-t)/0.25)
    cw,chh=960,330
    im=rrect(cw,chh,44,WHITE)
    g=ImageDraw.Draw(im)
    g.rounded_rectangle([cw-24,40,cw-12,chh-40],6,fill=GREEN)
    lab=text_img('משרד הבריאות ממליץ',50,GREEN,w='Bold'); im.alpha_composite(lab,(cw-60-lab.width,38))
    if t>=18.85:
        q1=text_img('לחצות לאורך',78,INK); q2=text_img('ולחתוך לחתיכות קטנות',66,INK)
        k=eout((t-18.85)/0.4)
        q1.putalpha(q1.getchannel('A').point(lambda v:int(v*k))); q2.putalpha(q2.getchannel('A').point(lambda v:int(v*clamp((t-19.7)/0.35))))
        im.alpha_composite(q1,(cw-60-q1.width,118)); im.alpha_composite(q2,(cw-60-q2.width,212))
    sh=shadowed(im,r=20,off=10,op=55)
    paste_center(fr,sh,W/2,300+40*(1-eout((t-a)/0.4)),alpha=al)

def overlays(fr,t):
    # S1-2 hero
    head(fr,t,0.15,5.8,[('ענב שלם',INK),('סכנת חנק לילדים',RED)],y=225)
    popchip(fr,t,3.75,5.8,C('round','עגול'),W/2+300,760)
    popchip(fr,t,4.50,5.8,C('smooth','חלק'),W/2-310,900)
    popchip(fr,t,5.15,5.8,C('flex','גמיש'),W/2+280,1130)
    # S3 airway
    head(fr,t,6.3,11.4,[('נתקע כמו פקק',INK)],y=215)
    popchip(fr,t,6.6,11.4,C('trach','קנה הנשימה',size=44,pad=26),W/2-300,1260)
    popchip(fr,t,8.95,11.4,C('noair','האוויר לא עובר','no',size=58),W/2+150,340)
    # S4-5 cut
    head(fr,t,11.55,16.2,[('חוצים לאורך',GREEN)],y=225)
    popchip(fr,t,11.7,16.2,C('ok1','לאורך','ok',size=54),W/2+290,360)
    popchip(fr,t,13.85,16.2,C('noround','כבר לא עגול','ok',size=54,bg=(234,248,238)),W/2-160,1290)
    moh_card(fr,t)
    # quarters
    head(fr,t,21.65,23.6,[('לפעוטות',INK),('ל־4 חלקים',GREEN)],y=225)
    # tomato
    head(fr,t,24.2,27.6,[('גם עגבניות שרי',RED),('וגם לילדים גדולים',INK)],y=225)
    scene_list(fr,t)
    scene_101(fr,t)
    scene_cta(fr,t)

def render_frame(fr_i):
    t=fr_i/FPS
    fr=BG.copy()
    layer3d(fr,t)
    overlays(fr,t)
    if not (27.6<=t<=36.7 or 36.8<=t or (16.35<=t<=21.6 and False)):
        captions(fr,t)
    return fr

if __name__=='__main__':
    mode=sys.argv[1]
    if mode=='stills':
        os.makedirs('stills',exist_ok=True)
        for s in sys.argv[2].split(','):
            t=float(s); render_frame(int(round(t*FPS))).convert('RGB').save(f'stills/{s}.jpg',quality=88)
    elif mode=='video':
        out=sys.argv[2]; n=int(DUR*FPS)
        p=subprocess.Popen(['ffmpeg','-y','-loglevel','error','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r',str(FPS),'-i','-',
            '-c:v','libx264','-preset','medium','-crf','18','-pix_fmt','yuv420p',out],stdin=subprocess.PIPE)
        for i in range(n):
            p.stdin.write(render_frame(i).convert('RGB').tobytes())
            if i%150==0: print('frame',i,flush=True)
        p.stdin.close(); p.wait()
