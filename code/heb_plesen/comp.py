import sys,math,random
sys.path.insert(0,'/home/user/heb/lib'); sys.path.insert(0,'/home/user/heb/plesen_comp')
from kit import *
from art import *
DUR=62.65
CH=[
 (0.16,1.77,'רואים נקודה ירוקה על הלחם,'),(2.08,3.84,'מורידים אותה ואוכלים את השאר?'),(4.60,5.15,'זה לא עובד.'),
 (5.40,7.40,'מה שרואים זה רק ההתחלה.'),(7.94,9.09,'עובש הוא פטרייה.'),(9.43,11.55,'הכתם הצבעוני הוא הנבגים שלה.'),
 (11.96,13.58,'אבל מתחת לפני השטח'),(13.58,15.08,'היא שולחת חוטים דקים,'),(15.36,16.01,'כמו שורשים,'),(16.15,17.57,'עמוק לתוך המזון.'),(18.00,18.83,'ואותם לא רואים.'),
 (19.29,20.45,'במזון רך ולח,'),(20.65,21.50,'כמו לחם,'),(21.75,22.25,'ריבה,'),(22.45,23.10,'יוגורט,'),(23.30,24.20,'גבינה רכה,'),(24.40,25.65,'עגבנייה או אוכל מבושל,'),
 (26.15,28.41,'החוטים מתפשטים מהר ועמוק.'),(29.19,31.40,'חלק מהעבשים מייצרים רעלנים,'),(31.87,33.70,'ולפעמים גדלים לידם גם חיידקים.'),
 (34.74,35.85,'לכן מזון רך ולח עם עובש'),(35.85,36.44,'לא מנקים.'),(36.83,38.49,'זורקים את כולו.'),
 (38.90,39.96,'יש יוצאים מן הכלל:'),(40.34,41.35,'גבינה קשה,'),(41.55,43.65,'וירקות ופירות קשים כמו גזר,'),(43.80,44.74,'פלפל או כרוב.'),
 (44.91,46.29,'שם העובש לא חודר עמוק.'),(46.79,48.65,'חותכים לפחות 2.5 ס״מ'),(48.65,50.22,'מסביב לכתם ומתחתיו,'),(50.56,51.98,'והסכין לא נוגעת בעובש.'),
 (52.71,53.32,'ועוד דבר:'),(53.59,55.18,'אל תריחו מזון עם עובש.'),(55.47,56.35,'שאיפת הנבגים'),(56.35,57.73,'עלולה לגרום לבעיות נשימה.'),
 (58.37,60.10,'שמרו את הסרטון ושלחו'),(60.10,62.22,'למי שתמיד רק מגרד את העובש וממשיך לאכול.'),
]
# ---------- cached art ----------
BREAD=bread_slice(720,760)
SPOT=mold_spot(300)
def bread_with_spot(g):
    b=BREAD.copy()
    if g>0.01:
        s=mold_spot(300,grow=1.0) if g>=0.999 else SPOT.resize((max(1,int(300*g)),max(1,int(300*g))),Image.LANCZOS)
        lay=Image.new('RGBA',b.size,(0,0,0,0)); lay.alpha_composite(s,(int(530-s.width/2),int(430-s.height/2)))
        lay.putalpha(ImageChops.multiply(lay.getchannel('A'),b.getchannel('A'))); b.alpha_composite(lay)
    return b
BREAD_SPOT=bread_with_spot(1.0)
SCRAPED=None
def scraped_bread():
    global SCRAPED
    if SCRAPED is None:
        b=BREAD.copy(); g=ImageDraw.Draw(b)
        g.ellipse([530-120,430-120,530+120,430+120],fill=(226,196,150,255))
        # faint remaining green threads at edges
        rng=random.Random(4)
        for k in range(70):
            a=rng.uniform(0,6.28); r=rng.uniform(60,125); x=530+math.cos(a)*r; y=430+math.sin(a)*r
            g.ellipse([x-3,y-3,x+3,y+3],fill=(110,150,100,150))
        SCRAPED=b
    return SCRAPED
SIDE=bread_side(900,620); DOME=mold_dome(360,200)
HY=Hyphae(450,210,300,560,seed=11)
HY_FAST=Hyphae(450,210,560,560,seed=21,n_roots=26,spread=1.3)
HY_SHALLOW=Hyphae(450,210,240,110,seed=31,n_roots=10)
def cross(t_grow,hy=HY,label_spores=0,food=None):
    cv=Image.new('RGBA',(900,840),(0,0,0,0)); cv.alpha_composite(food or SIDE,(0,210))
    hy.draw(cv,t_grow)
    cv.alpha_composite(DOME,(270,210-DOME.height+22))
    return cv
def arrow_label(fr,t,t0,t1,txt,x0,y0,x1,y1,col=INK):
    a=fade_window(t,t0,t1,0.25,0.2)
    if a<=0: return
    L=Image.new('RGBA',(W,H),(0,0,0,0)); g=ImageDraw.Draw(L)
    p=eout((t-t0)/0.4); xe=x0+(x1-x0)*p; ye=y0+(y1-y0)*p
    g.line([(x0,y0),(xe,ye)],fill=col+(255,),width=7)
    if p>0.95: g.ellipse([x1-12,y1-12,x1+12,y1+12],fill=col+(255,))
    ch=chip(txt,size=50,pad=28); L.alpha_composite(ch,(int(x0-ch.width/2),int(y0-ch.height/2)))
    if a<1: L.putalpha(L.getchannel('A').point(lambda v:int(v*a)))
    fr.alpha_composite(L)

# ---------- scenes ----------
def s_hero(fr,t):  # 0 - 5.4
    if t>5.6: return
    out=clamp((5.6-t)/0.3)
    sc=0.98+0.03*t/5
    if t<2.3: b=bread_with_spot(eout((t-0.3)/1.2)) if t<1.5 else BREAD_SPOT
    else: b=BREAD_SPOT
    # scrape 2.3-3.6
    if t>=2.4:
        p=clamp((t-2.4)/1.1)
        if p>=1: b=scraped_bread()
        else:
            b=BREAD_SPOT.copy(); s=scraped_bread(); m=Image.new('L',b.size,0)
            ImageDraw.Draw(m).rectangle([0,0,b.width*(0.2+0.8*p) if False else 410+240*p,b.height],fill=255)
            b=Image.composite(s,b,m)
    im=shadowed(b,r=26,off=16,op=70)
    paste_center(fr,im,W/2,800,scale=0.95*sc,alpha=out)
    if 2.3<=t<=3.9:  # knife
        p=clamp((t-2.4)/1.1); kn=emoji('🔪',300).rotate(-35,expand=True,resample=Image.BICUBIC)
        paste_center(fr,kn,W/2-60+240*p,640+40*math.sin(p*12),alpha=fade_window(t,2.3,3.9,0.2,0.2))
    popchip(fr,t,4.55,5.5,C('nowork','זה לא עובד','no',size=64),W/2,1180)
    head(fr,t,0.15,5.5,[('נקודה ירוקה על הלחם',INK)],y=230,size=84)
def s_cross(fr,t):  # 5.4 - 19.2
    if not (5.3<=t<=19.25): return
    a=fade_window(t,5.3,19.25,0.4,0.3)
    g=clamp((t-11.9)/5.6)
    cv=cross(ease(g))
    paste_center(fr,shadowed(cv,r=22,off=12,op=55),W/2,880,scale=1.0+0.04*clamp((t-5.3)/13),alpha=a)
    head(fr,t,5.45,19.2,[('מה שרואים',INK),('זה רק ההתחלה',RED)],y=225)
    popchip(fr,t,7.9,11.6,C('fungus','עובש = פטרייה',size=58),W/2-260,520)
    paste_center(fr,emoji('🍄',120),W/2+80,520,alpha=fade_window(t,8.0,11.6,0.25,0.2),scale=bout((t-8.0)/0.35))
    arrow_label(fr,t,9.45,11.7,'נבגים',W/2+300,520,W/2+70,610)
    arrow_label(fr,t,12.6,19.1,'חוטים דקים',W/2+300,1020,W/2+90,980,col=(52,110,70))
    popchip(fr,t,15.35,19.1,C('roots','כמו שורשים',size=52),W/2-280,1210)
    popchip(fr,t,18.0,19.1,C('unseen','לא רואים אותם','no',size=56),W/2,1330)
SOFT=[('🍞','לחם',20.65),('🍓','ריבה',21.75),('🥣','יוגורט',22.45),('🧈','גבינה רכה',23.30),('🍅','עגבנייה',24.40),('🍲','אוכל מבושל',25.05)]
_softcards={}
def softcard(i,kind=None):
    k=(i,kind)
    if k not in _softcards: e,l,_=SOFT[i]; _softcards[k]=emoji_card(e,l,kind,size=150,w=280,h=300)
    return _softcards[k]
def s_soft(fr,t):  # 19.29 - 28.5
    if not (19.2<=t<=29.0): return
    head(fr,t,19.3,28.9,[('מזון רך ולח',INK)],y=230)
    up=ease((t-26.0)/0.6)  # grid moves up/shrinks for spreading demo
    for i,(e,l,ts) in enumerate(SOFT):
        cx=W/2+(1-i%3)*320; cy=560+(i//3)*350
        cx2=W/2+(1-i)*170 if i<6 else cx; 
        x=cx+(W/2+(2.5-i)*165-cx)*up; y=cy+(430-cy)*up; s=1-0.45*up
        if t>=ts-0.15: paste_center(fr,softcard(i),x,y,alpha=clamp((t-ts+0.15)/0.12)*clamp((28.9-t)/0.25),scale=bout((t-ts+0.15)/0.35)*s)
    if t>=26.0:
        g=clamp((t-26.2)/2.0)
        cv=cross(eout(g),hy=HY_FAST)
        paste_center(fr,shadowed(cv,r=20,off=10,op=50),W/2,960,scale=0.82,alpha=fade_window(t,26.0,28.9,0.35,0.25))
        popchip(fr,t,26.4,28.9,C('fast','מהר ועמוק',size=56),W/2+260,1240)
def s_tox(fr,t):  # 29.19 - 34.7
    if not (29.0<=t<=34.75): return
    a=fade_window(t,29.0,34.75,0.3,0.25)
    head(fr,t,29.1,34.7,[('בתוך העובש',INK)],y=230)
    c1=emoji_card('☣️','רעלנים',size=200,w=380,h=420); c2=emoji_card('🦠','חיידקים',size=200,w=380,h=420)
    paste_center(fr,c1,W/2+210,820,alpha=a*clamp((t-29.6)/0.15),scale=bout((t-29.6)/0.4))
    paste_center(fr,c2,W/2-210,820,alpha=a*clamp((t-32.6)/0.15),scale=bout((t-32.6)/0.4))
    popchip(fr,t,30.3,34.7,C('invis','לא רואים ולא מריחים' if False else 'גם במקומות בלי כתם',size=48),W/2,1200) if False else None
def s_trash(fr,t):  # 34.74 - 38.7
    if not (34.6<=t<=38.75): return
    a=fade_window(t,34.6,38.75,0.3,0.25)
    head(fr,t,34.7,38.7,[('לא מנקים',RED),('זורקים את כולו',INK)],y=230)
    bin_=emoji('🗑️',360); paste_center(fr,bin_,W/2,1060,alpha=a,scale=bout((t-34.8)/0.4))
    for i in range(6):
        ts=36.9+i*0.17; p=ease((t-ts)/0.45)
        if t<ts: x=W/2+(1-i%3)*300; y=560+(i//3)*230; s=0.55
        else: x=W/2+((1-i%3)*300)*(1-p); y=(560+(i//3)*230)+(980-(560+(i//3)*230))*p; s=0.55*(1-0.7*p)
        if p<0.98: paste_center(fr,softcard(i),x,y,alpha=a,scale=s)
    popchip(fr,t,35.4,36.8,C('noscrape','לא מגרדים','no',size=58),W/2,1280)
HARD=[('🧀','גבינה קשה',40.34),('🥕','גזר',42.85),('🫑','פלפל',43.80),('🥬','כרוב',44.30)]
_hc={}
def hardcard(i):
    if i not in _hc: e,l,_=HARD[i]; _hc[i]=emoji_card(e,l,'ok',size=170,w=300,h=320,fill=(240,250,243))
    return _hc[i]
def s_hard(fr,t):  # 38.9 - 46.6
    if not (38.8<=t<=46.7): return
    a=fade_window(t,38.8,46.7,0.3,0.25)
    head(fr,t,38.9,46.6,[('יש יוצאים מן הכלל',GREEN)],y=230)
    up=ease((t-44.9)/0.5)
    for i,(e,l,ts) in enumerate(HARD):
        cx=W/2+(0.5-i%2)*360; cy=600+(i//2)*390
        x=cx+(W/2+(1.5-i)*240-cx)*up; y=cy+(480-cy)*up; s=1-0.3*up
        if t>=ts-0.15: paste_center(fr,hardcard(i),x,y,alpha=a*clamp((t-ts+0.15)/0.12),scale=bout((t-ts+0.15)/0.35)*s)
    paste_center(fr,text_img('ירקות ופירות קשים',58,INK),W/2,1355-0*up,alpha=a*fade_window(t,41.6,44.9,0.3,0.3))
    if t>=44.9:
        cv=cross(eout((t-45.0)/1.0),hy=HY_SHALLOW)
        paste_center(fr,shadowed(cv),W/2,1020,scale=0.72,alpha=fade_window(t,44.9,46.7,0.35,0.25))
        popchip(fr,t,45.2,46.7,C('shallow','לא חודר עמוק','ok',size=54),W/2+250,1280)
def cheese_block(w=620,h=420):
    im=Image.new('RGBA',(w,h),(0,0,0,0)); g=ImageDraw.Draw(im)
    g.rounded_rectangle([0,40,w-1,h-1],30,fill=(250,206,92)); g.rounded_rectangle([0,40,w-1,110],30,fill=(255,224,130))
    rng=random.Random(2)
    for k in range(9):
        x=rng.uniform(60,w-60); y=rng.uniform(150,h-50); r=rng.uniform(14,30); g.ellipse([x-r,y-r,x+r,y+r],fill=(236,178,60))
    return im
CHEESE=cheese_block(); CDOME=mold_dome(180,110,seed=4)
def s_cut(fr,t):  # 46.79 - 52.4
    if not (46.6<=t<=52.6): return
    a=fade_window(t,46.6,52.6,0.3,0.25)
    head(fr,t,46.8,52.5,[('חותכים מסביב ומתחת',INK)],y=230)
    cv=Image.new('RGBA',(760,620),(0,0,0,0)); cv.alpha_composite(CHEESE,(70,150))
    cv.alpha_composite(CDOME,(290,150+40-CDOME.height+18))
    HY_SHALLOW.draw(cv,1.0,off=(-70,0)) if False else None
    g=ImageDraw.Draw(cv)
    # small shallow threads under dome
    for k in range(14):
        x=300+k*12; g.line([(x,192),(x+random.Random(k).uniform(-10,10),232)],fill=(52,110,70,255),width=2)
    # dashed cut box: 2.5cm margin
    p=clamp((t-47.2)/1.6); box=[200,150,560,340]
    pts=[(box[0],box[1]+40),(box[0],box[3]),(box[2],box[3]),(box[2],box[1]+40)]
    segs=list(zip(pts[:-1],pts[1:])); tot=sum(math.dist(a_,b_) for a_,b_ in segs); drawn=tot*p
    for (x0,y0),(x1,y1) in segs:
        L=math.dist((x0,y0),(x1,y1)); n=int(L/26)
        for i in range(n):
            if drawn<=0: break
            f0=i/n; f1=min(1,(i+0.55)/n)
            g.line([(x0+(x1-x0)*f0,y0+(y1-y0)*f0),(x0+(x1-x0)*f1,y0+(y1-y0)*f1)],fill=RED+(255,),width=8); drawn-=L/n
    paste_center(fr,shadowed(cv),W/2,800,alpha=a)
    # margin labels
    popchip(fr,t,48.6,52.5,C('cm','2.5 ס״מ',size=56,bg=(255,236,236)),W/2+330,1000)
    popchip(fr,t,49.2,52.5,C('cm2','מסביב ומתחת',size=46),W/2-300,1110)
    if 50.5<=t<=52.6:
        kn=emoji('🔪',260).rotate(-80,expand=True,resample=Image.BICUBIC)
        paste_center(fr,kn,W/2-170+20*math.sin(t*6),660,alpha=fade_window(t,50.5,52.6,0.2,0.25))
    popchip(fr,t,50.6,52.5,C('knife','הסכין לא נוגעת בעובש','ok',size=50),W/2,1270)
def s_sniff(fr,t):  # 52.71 - 58.2
    if not (52.6<=t<=58.25): return
    a=fade_window(t,52.6,58.25,0.3,0.25)
    head(fr,t,52.7,58.2,[('אל תריחו',RED),('מזון עם עובש',INK)],y=230)
    paste_center(fr,emoji('👃',300),W/2,820,alpha=a,scale=bout((t-53.0)/0.4))
    if t>53.6:
        b=badge('no',140); paste_center(fr,b,W/2+150,700,alpha=a,scale=bout((t-53.7)/0.35))
    # spores floating
    rng=random.Random(5)
    for k in range(40):
        ph=(t*0.35+rng.random())%1; x=W/2+rng.uniform(-260,260)+30*math.sin(t*2+k); y=1180-ph*420
        r=rng.uniform(5,11); al=a*clamp((t-53.2)/0.5)*math.sin(math.pi*ph)
        if al>0.02:
            d=Image.new('RGBA',(30,30),(0,0,0,0)); ImageDraw.Draw(d).ellipse([15-r,15-r,15+r,15+r],fill=(70,120,80,int(200*al))); fr.alpha_composite(d,(int(x-15),int(y-15)))
    if t>=55.4:
        paste_center(fr,emoji('🫁',170),W/2-180,1240,alpha=a*clamp((t-55.5)/0.2),scale=bout((t-55.5)/0.35))
        popchip(fr,t,55.6,58.2,C('breath','בעיות נשימה',size=56),W/2+110,1240)
def render_frame(t):
    fr=BG.copy()
    s_hero(fr,t); s_cross(fr,t); s_soft(fr,t); s_tox(fr,t); s_trash(fr,t); s_hard(fr,t); s_cut(fr,t); s_sniff(fr,t)
    scene_cta(fr,t,58.3,[('שמרו את הסרטון',92,58.45),('ושלחו למי שתמיד רק מגרד',80,60.1),('את העובש וממשיך לאכול',72,61.0)],60.1)
    if t<58.3: captions(fr,t,CH)
    return fr
if __name__=='__main__': main(render_frame,DUR)
