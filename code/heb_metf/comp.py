# Metformin & B12 — Hebrew reel compositor (twin of RU Dd9g51GjXfY)
import sys,math,random
sys.path.insert(0,'/home/user/heb/lib')
from kit import *
DUR=71.19
BLUE=(52,120,200); PURPLE=(130,90,200)
CH=[
 (0.16,1.29,'סוכרת סוג שתיים,'),(1.84,3.31,'שנים על מטפורמין,'),(3.46,4.67,"גלוקומין או גלוקופאג'."),
 (4.99,6.80,'ופתאום כפות הרגליים נרדמות,'),(7.18,8.53,'יש עקצוץ באצבעות,'),(8.98,10.30,'וההליכה פחות יציבה.'),
 (11.04,13.22,'כולם חושבים שזו נוירופתיה סוכרתית.'),(14.00,15.20,'אבל לפעמים הסיבה היא'),(15.20,16.62,'חוסר בוויטמין B12.'),
 (17.05,19.05,'B12 חיוני לדם ולעצבים.'),(19.56,20.69,'הוא שומר על המיאלין,'),(20.91,22.67,'הבידוד של סיבי העצב.'),
 (23.12,24.30,'אצל חלק מהאנשים,'),(24.50,26.59,'מטפורמין מפחית את ספיגת הוויטמין.'),
 (26.96,28.50,'ככל שהטיפול ארוך יותר'),(28.50,29.65,'והמינון גבוה יותר,'),(29.89,30.99,'הסיכון עולה.'),
 (31.44,33.38,'באירופה זו תופעת לוואי שכיחה,'),(33.70,35.30,'עד אחד מכל עשרה מטופלים.'),
 (35.72,36.45,'הסימנים:'),(36.80,38.36,'נימול ועקצוץ ברגליים,'),(38.81,39.56,'חוסר יציבות,'),(39.99,40.55,'חולשה,'),
 (41.19,41.71,'אנמיה,'),(42.16,42.79,'עייפות,'),(43.15,44.58,'ובעיות זיכרון וריכוז.'),
 (45.34,47.64,'והחוסר יכול להופיע גם בלי אנמיה.'),(48.21,50.69,'לכן מי שנוטל מטפורמין לאורך זמן,'),
 (51.08,52.88,'כדאי לבדוק B12 מדי פעם,'),(53.35,54.70,'במיוחד כשיש אנמיה'),(54.70,56.07,'או נימול ברגליים.'),
 (56.48,58.95,'ובשום מקרה לא מפסיקים מטפורמין לבד.'),(59.22,61.20,'את החוסר מאבחנים ומטפלים,'),(61.39,62.73,'והטיפול בסוכרת ממשיך.'),
]
def W_(t,a,b,fi=0.3,fo=0.25): return fade_window(t,a,b,fi,fo)

# ---------- art ----------
def pill_bottle(w=300,h=400):
    im=Image.new('RGBA',(w,h),(0,0,0,0)); g=ImageDraw.Draw(im)
    g.rounded_rectangle([30,70,w-30,h-1],40,fill=(245,160,60)); g.rounded_rectangle([20,10,w-20,90],22,fill=(250,250,250))
    g.rounded_rectangle([55,150,w-55,h-60],18,fill=WHITE)
    t=text_img('מטפורמין',44,INK); im.alpha_composite(t,((w-t.width)//2,190))
    g.rounded_rectangle([90,262,w-90,276],7,fill=(220,228,232)); g.rounded_rectangle([110,296,w-110,308],6,fill=(220,228,232))
    return shadowed(im)
def nerve(p_my=1.0,w=860,h=300,glow=0):
    """axon with myelin segments; p_my = fraction of myelin segments shown"""
    im=Image.new('RGBA',(w,h),(0,0,0,0)); g=ImageDraw.Draw(im)
    cy=h//2
    g.rounded_rectangle([0,cy-14,w,cy+14],14,fill=(250,190,90))  # axon
    n=6; seg=(w-60)/n
    for i in range(n):
        if (i+0.5)/n>p_my: continue
        x0=30+i*seg+10; x1=30+(i+1)*seg-10
        g.rounded_rectangle([x0,cy-58,x1,cy+58],58,fill=(120,170,240))
        g.rounded_rectangle([x0+12,cy-44,x1-12,cy-26],9,fill=(170,205,250))
    if glow>0:
        for k in range(5):
            x=30+((glow*3+k/5)%1)*(w-60)
            g.ellipse([x-16,cy-16,x+16,cy+16],fill=(255,240,120,220))
    return im
def person(col,d=110):
    im=Image.new('RGBA',(d,int(d*1.5)),(0,0,0,0)); g=ImageDraw.Draw(im)
    g.ellipse([d*0.3,0,d*0.7,d*0.4],fill=col); g.rounded_rectangle([d*0.15,d*0.48,d*0.85,d*1.5],int(d*0.3),fill=col)
    return im
def risk_chart(p,w=820,h=520):
    im=Image.new('RGBA',(w,h),(0,0,0,0)); g=ImageDraw.Draw(im)
    g.rounded_rectangle([0,0,w-1,h-1],44,fill=WHITE)
    ox,oy=110,h-90; g.line([(ox,60),(ox,oy),(w-60,oy)],fill=INK,width=7)
    # axis labels (RTL page, but chart x grows left->right like time)
    t=text_img('זמן ומינון',40,INK); im.alpha_composite(t,(w-60-t.width,oy+18))
    t=text_img('סיכון',40,INK).rotate(90,expand=True); im.alpha_composite(t,(30,70))
    pts=[]
    for i in range(41):
        x=i/40
        if x>p: break
        pts.append((ox+x*(w-200),oy-(x**1.7)*(oy-90)))
    if len(pts)>1: g.line(pts,fill=RED,width=12,joint='curve')
    if pts: x,y=pts[-1]; g.ellipse([x-16,y-16,x+16,y+16],fill=RED)
    return shadowed(im)

# ---------- scenes ----------
def s_open(fr,t):  # 0 - 4.9
    if t>4.95: return
    a=W_(t,-1,4.95)
    head(fr,t,0.0,4.9,[('סוכרת סוג 2',INK),('שנים על מטפורמין',BLUE)],y=230)
    paste_center(fr,pill_bottle(),W/2,800,alpha=a,scale=bout((t-0.1)/0.45))
    for i,e in enumerate('💊💊💊'):
        ts=1.9+i*0.25
        paste_center(fr,emoji('💊',110),W/2+(i-1)*190+20*math.sin(t*2+i),1110,alpha=a*clamp((t-ts)/0.15),scale=bout((t-ts)/0.4))
    popchip(fr,t,3.46,4.9,C('glm','גלוקומין',size=54),W/2+190,1290)
    popchip(fr,t,3.9,4.9,C('glp',"גלוקופאג'",size=54),W/2-190,1290)
def tingles(fr,t,cx,cy,a,n=14,R=200,seed=1):
    rng=random.Random(seed)
    for k in range(n):
        ph=(t*1.6+rng.random())%1; ang=rng.uniform(0,6.28); r=R*(0.5+0.6*ph)
        x=cx+math.cos(ang)*r; y=cy+math.sin(ang)*r*0.8; al=a*math.sin(math.pi*ph)
        if al<0.05: continue
        d=Image.new('RGBA',(40,40),(0,0,0,0)); g=ImageDraw.Draw(d)
        g.line([(8,20),(16,10),(24,30),(32,20)],fill=(255,190,40,int(255*al)),width=5)
        fr.alpha_composite(d,(int(x-20),int(y-20)))
def s_feet(fr,t):  # 4.9 - 10.6
    if not (4.85<=t<=10.75): return
    a=W_(t,4.85,10.75)
    head(fr,t,4.95,10.7,[('ופתאום...',INK)],y=230)
    sw=6*math.sin(t*9)*clamp((t-8.9)/0.3) if t>8.9 else 0
    paste_center(fr,emoji('🦶',330).rotate(sw,resample=Image.BICUBIC,expand=True),W/2+150,780,alpha=a,scale=bout((t-5.0)/0.45))
    paste_center(fr,emoji('🦶',330).transpose(Image.FLIP_LEFT_RIGHT).rotate(-sw,resample=Image.BICUBIC,expand=True),W/2-150,800,alpha=a,scale=bout((t-5.15)/0.45))
    if t>7.1: tingles(fr,t,W/2,790,a*clamp((t-7.15)/0.3),n=18,R=260)
    popchip(fr,t,5.6,10.7,C('numb','נרדמות',size=54),W/2+300,1100)
    popchip(fr,t,7.2,10.7,C('ting','עקצוץ',size=54),W/2-300,1100)
    popchip(fr,t,8.98,10.7,C('walk','הליכה לא יציבה',size=54),W/2,1260)
def s_neuro(fr,t):  # 10.9 - 16.9
    if not (10.85<=t<=16.95): return
    a=W_(t,10.85,16.95)
    flip=ease((t-13.9)/0.5)
    head(fr,t,11.0,13.9,[('נוירופתיה סוכרתית?',INK)],y=260)
    if t<14.4:
        paste_center(fr,emoji('🤔',300),W/2,800,alpha=a*(1-flip),scale=bout((t-11.1)/0.45))
    if t>13.9:
        head(fr,t,14.0,16.9,[('לפעמים הסיבה אחרת',RED)],y=260,size=84)
        b=rrect(460,460,230,(255,236,236)); paste_center(b,text_img('B12',190,RED),230,230)
        paste_center(fr,shadowed(b),W/2,820,alpha=a,scale=bout((t-15.2)/0.5))
        popchip(fr,t,15.5,16.9,C('def','חוסר',size=60,bg=RED,fg=WHITE),W/2,1150)
def s_myelin(fr,t):  # 16.9 - 22.9
    if not (16.85<=t<=22.95): return
    a=W_(t,16.85,22.95)
    head(fr,t,17.0,22.9,[('B12 חיוני',INK),('לדם ולעצבים',BLUE)],y=230)
    paste_center(fr,emoji_card('🩸','דם',size=150,w=260,h=290),W/2+170,690,alpha=a*clamp((t-17.6)/0.15),scale=bout((t-17.6)/0.4)*clamp(1-0.0*(t-19)))
    paste_center(fr,emoji_card('🧠','עצבים',size=150,w=260,h=290),W/2-170,690,alpha=a*clamp((t-18.2)/0.15),scale=bout((t-18.2)/0.4))
    if t>19.4:
        p=clamp((t-19.6)/1.0)
        paste_center(fr,shadowed(nerve(p,glow=t)),W/2,1080,alpha=a*clamp((t-19.45)/0.3))
        popchip(fr,t,19.9,22.9,C('my','מיאלין',size=54,bg=(225,236,252)),W/2+250,935)
        popchip(fr,t,21.0,22.9,C('ins','הבידוד של סיבי העצב',size=50),W/2,1250)
def s_absorb(fr,t):  # 22.9 - 31.25
    if not (22.85<=t<=31.3): return
    a=W_(t,22.85,31.3)
    if t<26.9:
        head(fr,t,23.0,26.85,[('מטפורמין',BLUE),('מפחית ספיגה',INK)],y=230)
        paste_center(fr,emoji_card('💊','מטפורמין',size=150,w=280,h=300),W/2+260,820,alpha=a*clamp((t-24.4)/0.15),scale=bout((t-24.4)/0.4))
        # B12 dots flowing right->left, blocked when pill present
        blk=clamp((t-25.0)/0.6)
        for k in range(9):
            ph=(t*0.5+k/9)%1; x=W/2+120-ph*560; y=820+60*math.sin(ph*6+k)
            pass_=(k%3==0) or blk<0.5
            if not pass_ and x<W/2-40: continue
            d=rrect(120,70,35,(255,236,236)); paste_center(d,text_img('B12',38,RED),60,35)
            paste_center(fr,d,x,y,alpha=a*clamp((t-23.2)/0.3)*math.sin(math.pi*ph)**0.4)
        paste_center(fr,emoji('🩸',170),W/2-360,820,alpha=a*clamp((t-23.3)/0.3))
        if t>25.0:
            ar=Image.new('RGBA',(110,150),(0,0,0,0)); ga=ImageDraw.Draw(ar)
            ga.rectangle([38,0,72,90],fill=RED); ga.polygon([(0,80),(110,80),(55,150)],fill=RED)
            paste_center(fr,ar,W/2-180,1130,alpha=a*clamp((t-25.1)/0.2),scale=bout((t-25.1)/0.35))
            popchip(fr,t,25.2,26.85,C('abs','פחות B12 נספג',size=54),W/2+120,1130)
        popchip(fr,t,23.1,26.85,C('some','אצל חלק מהאנשים',size=48),W/2,1300)
    else:
        head(fr,t,26.95,31.25,[('הסיכון עולה',RED)],y=240)
        p=clamp((t-27.0)/3.0)
        paste_center(fr,risk_chart(eout(p)),W/2,860,alpha=a*clamp((t-26.95)/0.3))
        popchip(fr,t,27.1,31.25,C('long','טיפול ארוך',size=50),W/2+230,1240)
        popchip(fr,t,28.5,31.25,C('dose','מינון גבוה',size=50),W/2-230,1240)
def s_eu(fr,t):  # 31.3 - 35.55
    if not (31.25<=t<=35.6): return
    a=W_(t,31.25,35.6)
    head(fr,t,31.4,35.5,[('תופעת לוואי שכיחה',INK)],y=240)
    paste_center(fr,emoji('🇪🇺',180),W/2,560,alpha=a,scale=bout((t-31.5)/0.4))
    for i in range(10):
        ts=33.7+i*0.07; col=RED if i==9 else (190,205,212)
        x=W/2+(2-i%5)*150; y=860+(i//5)*190
        paste_center(fr,person(col,100),x,y,alpha=a*clamp((t-ts)/0.12),scale=bout((t-ts)/0.35)*(1.12 if (i==9 and t>34.6) else 1))
    popchip(fr,t,34.4,35.5,C('one10','עד 1 מכל 10',size=60,bg=RED,fg=WHITE),W/2,1290)
SYM=[('🦶','נימול ועקצוץ',36.80),('🚶','חוסר יציבות',38.81),('😮‍💨','חולשה',39.99),('🩸','אנמיה',41.19),('😴','עייפות',42.16),('🧠','זיכרון וריכוז',43.15)]
_sc={}
def symcard(i):
    if i not in _sc: e,l,_=SYM[i]; _sc[i]=emoji_card(e,l,size=130,w=290,h=270)
    return _sc[i]
def s_sym(fr,t):  # 35.6 - 48.0
    if not (35.55<=t<=48.05): return
    a=W_(t,35.55,48.05)
    head(fr,t,35.7,48.0,[('הסימנים',INK)],y=230)
    for i,(e,l,ts) in enumerate(SYM):
        x=W/2+(1-i%3)*320; y=560+(i//3)*330
        sc=1.0; al=a*clamp((t-ts+0.1)/0.12)
        if t>45.2 and i!=3: al*=1-0.65*clamp((t-45.3)/0.3)
        if t>45.2 and i==3: sc=1+0.12*clamp((t-45.3)/0.3)
        if t>=ts-0.1: paste_center(fr,symcard(i),x,y,alpha=al,scale=bout((t-ts+0.1)/0.35)*sc)
    if t>45.3:
        b=badge('no',90); paste_center(fr,b,W/2+(1-0)*320*0+W/2*0+ (W/2-320*-1) - W/2 + 115, 560+330-110, alpha=a*clamp((t-46.2)/0.15),scale=bout((t-46.2)/0.35))
        popchip(fr,t,45.5,48.0,C('noan','גם בלי אנמיה',size=58,bg=(255,236,236)),W/2,1250)
def s_test(fr,t):  # 48.0 - 56.3
    if not (47.95<=t<=56.35): return
    a=W_(t,47.95,56.35)
    head(fr,t,48.1,56.3,[('לוקחים מטפורמין',BLUE),('לאורך זמן?',INK)],y=230)
    paste_center(fr,emoji_card('🧪','בדיקת B12',size=170,w=360,h=340),W/2+170,820,alpha=a*clamp((t-51.0)/0.15),scale=bout((t-51.0)/0.4))
    paste_center(fr,emoji_card('🔁','מדי פעם',size=170,w=300,h=340),W/2-210,820,alpha=a*clamp((t-52.1)/0.15),scale=bout((t-52.1)/0.4))
    if t<50.9: paste_center(fr,emoji('💊',240),W/2,820,alpha=a*clamp((t-48.3)/0.2)*clamp((51.0-t)/0.2),scale=bout((t-48.3)/0.4))
    popchip(fr,t,53.4,56.3,C('esp','במיוחד:',size=50,bg=(225,236,252)),W/2+300,1110)
    popchip(fr,t,53.9,56.3,C('an','🩸 אנמיה' if False else 'אנמיה',size=54),W/2+40,1230)
    popchip(fr,t,54.8,56.3,C('nm','נימול ברגליים',size=54),W/2-250,1230)
def s_stop(fr,t):  # 56.3 - 63.0
    if not (56.25<=t<=63.05): return
    a=W_(t,56.25,63.05)
    head(fr,t,56.4,63.0,[('לא מפסיקים לבד',RED)],y=240)
    paste_center(fr,emoji('💊',300),W/2,720,alpha=a,scale=bout((t-56.5)/0.4))
    if t>57.6:
        paste_center(fr,badge('no',150),W/2+150,600,alpha=a,scale=bout((t-57.7)/0.35))
    popchip(fr,t,59.3,63.0,C('dx','מאבחנים ומטפלים בחוסר','ok',size=52),W/2,1030)
    popchip(fr,t,61.4,63.0,C('cont','הטיפול בסוכרת ממשיך','ok',size=52),W/2,1170)
NEXT=[('💉','זריקות',67.04),('💊','כדורים',67.76),('👅','מתחת ללשון',68.30)]
def s_end(fr,t):  # 62.9 -
    if t<62.85: return
    if t<65.5:
        scene_cta(fr,t,62.9,[('שמרו את הסרטון',92,63.0),('והראו להורים',84,64.0)],63.9)
        return
    a=clamp((t-65.5)/0.3)
    head(fr,t,65.55,71.3,[('בסרטון הבא',BLUE)],y=260)
    for i,(e,l,ts) in enumerate(NEXT):
        paste_center(fr,emoji_card(e,l,size=150,w=290,h=300),W/2+(1-i)*320,760,alpha=a*clamp((t-ts)/0.12),scale=bout((t-ts)/0.4))
    if t>69.0:
        paste_center(fr,text_img('איזו צורה של B12',80,INK),W/2,1120,alpha=eout((t-69.1)/0.3))
        paste_center(fr,text_img('עובדת?',96,RED),W/2,1240,alpha=eout((t-69.6)/0.3))
def render_frame(t):
    fr=BG.copy()
    for s in (s_open,s_feet,s_neuro,s_myelin,s_absorb,s_eu,s_sym,s_test,s_stop,s_end): s(fr,t)
    if t<62.85: captions(fr,t,CH)
    return fr
if __name__=='__main__': main(render_frame,DUR)
