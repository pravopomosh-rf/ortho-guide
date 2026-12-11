# Rabies (כלבת) — Hebrew reel compositor (twin of RU rabies reel)
import sys,math,random
sys.path.insert(0,'/home/user/heb/lib')
from kit import *
DUR=52.6
BLUE=(52,120,200)
CH=[
 (0.25,1.62,'כלבת היא אחת המחלות'),(1.62,3.45,'הנגיפיות המסוכנות ביותר ברפואה.'),
 (4.05,5.15,'בדרך כלל נדבקים'),(5.15,6.53,'מנשיכה של בעל חיים נגוע.'),
 (6.97,8.55,'בישראל בעיקר כלבים משוטטים'),(8.55,9.35,'וחיות בר,'),(9.50,10.50,'כמו תנים ושועלים.'),
 (11.00,11.55,'אבל גם שריטה,'),(11.60,12.85,'או רוק שמגיע לפצע,'),(12.90,14.10,'עלולים להדביק,'),(14.30,15.28,'כולל מעטלפים.'),
 (15.75,17.50,'אחרי שהנגיף חודר לרקמות,'),(17.75,19.35,'הוא נע לאורך העצבים'),(19.40,19.95,'אל המוח.'),
 (20.75,21.90,'כל עוד אין תסמינים,'),(22.00,23.45,'אפשר להציל את האדם'),(23.50,24.05,'בטיפול מונע.'),
 (24.75,26.40,'אבל כשמופיעים דלקת מוח,'),(26.75,27.65,'פחד ממים'),(27.95,29.20,'והתכווצויות בגרון'),(29.20,29.95,'בזמן בליעה,'),
 (30.40,31.35,'המחלה כמעט תמיד'),(31.45,32.55,'קטלנית.'),
 (33.30,34.10,'הכלל החשוב:'),(34.75,36.45,'אחרי נשיכה או שריטה,'),(36.95,38.70,'שוטפים מיד את הפצע'),(38.85,39.95,'היטב במים ובסבון,'),
 (40.35,42.10,'ופונים מיד ללשכת הבריאות'),(42.30,43.00,'או לבית החולים.'),(43.50,44.35,'לא דוחים למחר.'),
 (45.10,46.10,'ייתכן שיהיה צורך'),(46.10,47.15,'בסדרת חיסונים,'),(47.30,48.30,'ולפעמים גם בנוגדנים.'),
]
def W_(t,a,b,fi=0.3,fo=0.25): return fade_window(t,a,b,fi,fo)
def ecard(e,l,**kw): return emoji_card(e,l,**kw)
_cc={}
def EC(k,e,l,**kw):
    if k not in _cc: _cc[k]=emoji_card(e,l,**kw)
    return _cc[k]
def pop(fr,t,ts,img,x,y,a=1.0,sc=1.0):
    if t<ts-0.02: return
    paste_center(fr,img,x,y,alpha=a*clamp((t-ts)/0.12),scale=bout((t-ts)/0.4)*sc)

# ---------- art ----------
def virus(d=300,col=(200,70,80)):
    im=Image.new('RGBA',(d,d),(0,0,0,0)); g=ImageDraw.Draw(im); c=d/2; r=d*0.28
    for k in range(10):
        an=k*math.pi/5; x=c+math.cos(an)*r*1.45; y=c+math.sin(an)*r*1.45
        g.line([(c+math.cos(an)*r,c+math.sin(an)*r),(x,y)],fill=col,width=int(d*0.035))
        g.ellipse([x-d*0.05,y-d*0.05,x+d*0.05,y+d*0.05],fill=col)
    g.ellipse([c-r,c-r,c+r,c+r],fill=col)
    g.ellipse([c-r*0.55,c-r*0.6,c-r*0.15,c-r*0.2],fill=(235,130,140))
    return im
def nerve_path(p,w=760,h=900,glow=0.0):
    """nerve from wound (bottom) curving up to brain (top); p=fraction of virus travel"""
    im=Image.new('RGBA',(w,h),(0,0,0,0)); g=ImageDraw.Draw(im)
    pts=[(w*0.5+math.sin(i/40*math.pi*1.6)*w*0.22, h-60-(h-170)*i/40) for i in range(41)]
    g.line(pts,fill=(250,200,110),width=30,joint='curve')
    g.line(pts,fill=(255,225,160),width=12,joint='curve')
    for k in range(6):
        q=clamp(p-k*0.06)
        if q<=0: continue
        x,y=pts[int(q*40)]
        v=virus(70); im.alpha_composite(v,(int(x-35),int(y-35)))
    return im

# ---------- scenes ----------
def s_intro(fr,t):  # 0 - 3.75
    if t>3.8: return
    a=W_(t,-1,3.8)
    head(fr,t,0.0,3.75,[('כלבת',RED),('מחלה נגיפית מסוכנת',INK)],y=230,size=104)
    v=virus(420).rotate(t*25,resample=Image.BICUBIC)
    paste_center(fr,v,W/2,830,alpha=a,scale=bout((t-0.15)/0.5)*(1+0.03*math.sin(t*5)))
    popchip(fr,t,1.7,3.75,C('dang','⚠ ביותר ברפואה' if False else 'מהמסוכנות ביותר',size=56,bg=RED,fg=WHITE),W/2,1200)
def s_bite(fr,t):  # 3.75 - 6.8
    if not (3.7<=t<=6.85): return
    a=W_(t,3.7,6.85)
    head(fr,t,3.85,6.8,[('איך נדבקים?',INK)],y=240)
    pop(fr,t,4.1,emoji('🐕',360),W/2+120,800,a)
    pop(fr,t,5.2,EC('bite','🦷','נשיכה',size=140,w=280,h=290),W/2-250,860,a)
    popchip(fr,t,5.6,6.8,C('inf','בעל חיים נגוע',size=56),W/2,1220)
def s_israel(fr,t):  # 6.8 - 10.75
    if not (6.75<=t<=10.8): return
    a=W_(t,6.75,10.8)
    head(fr,t,6.9,10.75,[('בישראל',BLUE)],y=230)
    paste_center(fr,emoji('🇮🇱',150),W/2,420,alpha=a*clamp((t-7.0)/0.2),scale=bout((t-7.0)/0.4))
    pop(fr,t,7.6,EC('dog','🐕','כלבים משוטטים',size=150,w=330,h=320),W/2+190,760,a)
    pop(fr,t,8.6,EC('wild','🌳','חיות בר',size=150,w=330,h=320),W/2-190,760,a)
    pop(fr,t,9.55,EC('jack','🐺','תנים',size=150,w=300,h=320),W/2+190,1110,a)
    pop(fr,t,10.05,EC('fox','🦊','שועלים',size=150,w=300,h=320),W/2-190,1110,a)
def s_other(fr,t):  # 10.75 - 15.55
    if not (10.7<=t<=15.6): return
    a=W_(t,10.7,15.6)
    head(fr,t,10.85,15.55,[('גם בלי נשיכה',RED)],y=240)
    pop(fr,t,11.0,EC('scr','🐾','שריטה',size=150,w=300,h=320),W/2+330,760,a)
    pop(fr,t,11.65,EC('sal','💧','רוק על פצע',size=150,w=300,h=320),W/2,760,a)
    pop(fr,t,14.3,EC('bat','🦇','עטלפים',size=150,w=300,h=320),W/2-330,760,a)
    popchip(fr,t,12.9,15.55,C('can','עלולים להדביק',size=58,bg=(255,236,236)),W/2,1120)
def s_nerve(fr,t):  # 15.55 - 20.45
    if not (15.5<=t<=20.5): return
    a=W_(t,15.5,20.5)
    head(fr,t,15.65,20.45,[('הנגיף נע',INK),('לאורך העצבים',BLUE)],y=210)
    p=clamp((t-17.6)/2.2)
    paste_center(fr,nerve_path(eout(p)),W/2,880,alpha=a*clamp((t-15.8)/0.3))
    pop(fr,t,15.8,EC('wnd','🩹','פצע',size=120,w=230,h=250),W/2+260,1280,a)
    pop(fr,t,19.4,EC('brn','🧠','מוח',size=120,w=230,h=250),W/2-330,560,a)
    popchip(fr,t,17.75,20.45,C('nrv','עצבים',size=54,bg=(255,240,215)),W/2+290,880)
def s_window(fr,t):  # 20.45 - 24.45
    if not (20.4<=t<=24.5): return
    a=W_(t,20.4,24.5)
    head(fr,t,20.6,24.45,[('כל עוד אין תסמינים',GREEN)],y=240)
    pop(fr,t,21.2,emoji('💉',300),W/2,780,a)
    if t>22.0: paste_center(fr,badge('ok',120),W/2+150,650,alpha=a,scale=bout((t-22.1)/0.35))
    popchip(fr,t,22.1,24.45,C('save','אפשר להציל',size=62,bg=GREEN,fg=WHITE),W/2,1080)
    popchip(fr,t,23.5,24.45,C('pep','טיפול מונע',size=56),W/2,1220)
SYM=[('🧠','דלקת מוח',24.9),('🚱','פחד ממים',26.8),('😖','התכווצויות',28.0)]
def s_sym(fr,t):  # 24.45 - 33.0
    if not (24.4<=t<=33.05): return
    a=W_(t,24.4,33.05)
    head(fr,t,24.6,33.0,[('כשמופיעים תסמינים',RED)],y=240)
    dim=1-0.6*clamp((t-30.4)/0.4)
    for i,(e,l,ts) in enumerate(SYM):
        pop(fr,t,ts,EC('sy%d'%i,e,l,size=140,w=300,h=310),W/2+(1-i)*320,720,a*dim)
    popchip(fr,t,28.1,30.4,C('swl','בגרון, בזמן בליעה',size=54,bg=(255,236,236)),W/2-250,940)
    if t>30.4:
        popchip(fr,t,30.45,33.0,C('fat','כמעט תמיד קטלנית',size=70,bg=RED,fg=WHITE),W/2,1110)
def s_wash(fr,t):  # 33.0 - 40.25
    if not (32.95<=t<=40.3): return
    a=W_(t,32.95,40.3)
    head(fr,t,33.2,40.25,[('הכלל החשוב',GREEN),('אחרי נשיכה או שריטה',INK)],y=220)
    if t<37.2:
        fo=clamp((37.15-t)/0.25)
        pop(fr,t,34.85,EC('bt2','🦷','נשיכה',size=150,w=300,h=320),W/2+190,780,a*fo)
        pop(fr,t,35.9,EC('sc2','🐾','שריטה',size=150,w=300,h=320),W/2-190,780,a*fo)
    pop(fr,t,37.0,EC('wat','🚰','מים',size=150,w=300,h=320),W/2+190,780,a)
    pop(fr,t,39.0,EC('soap','🧼','סבון',size=150,w=300,h=320),W/2-190,780,a)
    popchip(fr,t,36.95,40.25,C('now','שוטפים מיד',size=64,bg=GREEN,fg=WHITE),W/2,1110)
    popchip(fr,t,38.85,40.25,C('well','היטב',size=54),W/2,1240)
def s_go(fr,t):  # 40.25 - 44.65
    if not (40.2<=t<=44.7): return
    a=W_(t,40.2,44.7)
    head(fr,t,40.35,44.65,[('ופונים מיד',INK)],y=240)
    pop(fr,t,41.2,EC('lis','🏛️','לשכת הבריאות',size=140,w=330,h=310),W/2+215,760,a)
    if t>42.25: paste_center(fr,text_img('או',64,INK),W/2,760,alpha=a*eout((t-42.3)/0.3))
    pop(fr,t,42.4,EC('hos','🏥','בית חולים',size=140,w=300,h=310),W/2-215,760,a)
    if t>43.45:
        popchip(fr,t,43.5,44.65,C('tmr','לא דוחים למחר',size=66,bg=RED,fg=WHITE),W/2,1110)
        pop(fr,t,43.6,emoji('⏰',120),W/2+330,1110-120,a)
def s_vac(fr,t):  # 44.65 - 48.75
    if not (44.6<=t<=48.8): return
    a=W_(t,44.6,48.8)
    head(fr,t,44.8,48.75,[('ייתכן שיהיה צורך',INK)],y=240)
    pop(fr,t,46.1,EC('vac','💉','סדרת חיסונים',size=150,w=330,h=320),W/2+190,780,a)
    pop(fr,t,47.3,EC('ab','🛡️','נוגדנים',size=150,w=300,h=320),W/2-190,780,a)
    popchip(fr,t,47.3,48.75,C('some','לפעמים',size=52,bg=(225,236,252)),W/2-190,1010)
def s_end(fr,t):
    if t<48.7: return
    scene_cta(fr,t,48.75,[('שמרו את הסרטון',92,49.05),('ושלחו למי',80,50.0),('שמטייל בטבע',80,50.55)],50.0)
def render_frame(t):
    fr=BG.copy()
    for s in (s_intro,s_bite,s_israel,s_other,s_nerve,s_window,s_sym,s_wash,s_go,s_vac,s_end): s(fr,t)
    if t<48.65: captions(fr,t,CH)
    return fr
if __name__=='__main__': main(render_frame,DUR)
