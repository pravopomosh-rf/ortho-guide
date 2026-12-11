# Forxiga / Jardiance (SGLT2) — Hebrew twin of RU reel DeOWOSczwIX (08.10)
import sys,math,random,json,os
sys.path.insert(0,'/home/user/heb/lib'); sys.path.insert(0,'/home/user/heb/forsiga_comp')
from kit import *
from art import nephron,pill,FX,JD,GLU,VES
BLUE=(52,120,200)
PH=[ # (key, caption text) — order = voiceover order
 ('t0',"פורסיגה או ג'ארדיאנס,"),('t1','מה עדיף?'),('t2','בואו נראה איך הן פועלות.'),
 ('k0','בכל כליה יש בערך'),('k1','מיליון נפרונים.'),('k2','כל נפרון מתחיל בפקעית,'),('k3','רשת של כלי דם קטנים'),('k4','שפועלת כמו מסנן.'),
 ('k5','מים, מלחים וגלוקוז'),('k6','עוברים אל הצינורית.'),('k7','תאי הדם וחלבונים גדולים'),('k8','נשארים בכלי הדם.'),
 ('g0','בתחילת הצינורית'),('g1','רוב הגלוקוז חוזר לדם'),('g2','דרך התאים של הדופן.'),('g3','כאן פועל הנשא SGLT2.'),('g4','הוא נמצא על פני התא,'),('g5','בצד של הצינורית.'),
 ('b0','פורסיגה, או דפגליפלוזין,'),('b1',"וג'ארדיאנס, או אמפגליפלוזין,"),('b2','חוסמות בדיוק את הנשא הזה.'),('b3','חלק מהגלוקוז נשאר בצינורית'),('b4','ויוצא בשתן.'),('b5','גם הפרשת המים והנתרן עולה.'),
 ('s0','בסוכרת סוג שתיים'),('s1','הסוכר בדם יורד,'),('s2','אבל כשתפקוד הכליות נמוך,'),('s3','ההשפעה הזאת חלשה יותר.'),
 ('h0','עם זאת, ההשפעה'),('h1','על הלב והכליות'),('h2','לא מסתכמת בהורדת הסוכר.'),('h3','בחולים עם אי ספיקת לב'),('h4','שתי התרופות מפחיתות'),('h5','את הסיכון לאשפוזים,'),
 ('h6','ובמחלת כליות כרונית'),('h7','הן מאטות את התקדמות המחלה.'),('h8','התועלת הוכחה'),('h9','גם אצל אנשים בלי סוכרת.'),
 ('d0','אז במה הן שונות?'),('d1','אלה מולקולות שונות,'),('d2','ולכל אחת המחקרים שלה.'),('d3','במחקרים האקראיים הגדולים האלה,'),('d4','כל תרופה הושוותה לפלצבו.'),
 ('d5','אי אפשר להשוות ישירות'),('d6','אחוזים בין המחקרים,'),('d7','כי המשתתפים והתנאים היו שונים.'),('d8','לא הוכח שאחת מהן'),('d9','טובה יותר לכולם.'),
 ('m0','גם העלונים שונים.'),('m1','המינון המקובל של פורסיגה'),('m2','למבוגרים הוא עשרה מיליגרם ביום.'),('m3','גם המינון ההתחלתי'),('m4',"של ג'ארדיאנס הוא עשרה."),
 ('m5','בסוכרת סוג שתיים הרופא יכול'),('m6',"להעלות את ג'ארדיאנס לעשרים וחמישה,"),('m7','לאיזון נוסף של הסוכר,'),('m8','אם התרופה נסבלת היטב'),('m9','ותפקוד הכליות מאפשר.'),
 ('n0','באי ספיקת לב'),('n1','ובמחלת כליות כרונית,'),('n2','המינון המומלץ של שתי התרופות'),('n3','הוא עשרה מיליגרם.'),('n4','יותר לא אומר טוב יותר.'),
 ('e0','לכל תרופה העלון קובע'),('e1','סף משלו של תפקוד כליות'),('e2','להתחלת הטיפול.'),('e3','אלה ספים להתחלה בלבד,'),('e4','ואת ההמשך מעריכים בנפרד.'),('e5','בארצות שונות'),('e6','העלונים יכולים להיות שונים.'),
 ('r0','הסיכונים של שתי התרופות'),('r1','דומים ברובם,'),('r2','למשל זיהומים פטרייתיים'),('r3','באיברי המין'),('r4','והתייבשות.'),
 ('r5','יכול להופיע גם מצב מסוכן'),('r6','שנקרא קטואצידוזיס,'),('r7','הצטברות של חומצות בדם.'),
 ('f0','לכן חשובים הסבילות,'),('f1','התרופות האחרות'),('f2','והמצב של האדם.'),
 ('c0','הרופא בוחר לפי המטרה:'),('c1','סוכר, לב או כליות,'),('c2','בהתחשב בבדיקות ובעלון המקומי.'),('c3','גם המחיר והזמינות חשובים.'),('c4','אל תחליפו תרופה או מינון בעצמכם.'),
]
TF='/home/user/heb/forsiga_comp/times.json'
if os.path.exists(TF): TIMES=json.load(open(TF))
else:  # placeholder: ~2.3 words/s, 0.45 s pause per phrase
    TIMES={}; t=0.25
    for k,s in PH:
        d=len(s.split())/2.3; TIMES[k]=[round(t,2),round(t+d,2)]; t+=d+0.25
S=lambda k:TIMES[k][0]; E=lambda k:TIMES[k][1]
CH=[(TIMES[k][0],TIMES[k][1],s) for k,s in PH]
VO_END=E('c4'); DUR=round(VO_END+4.2,2)
def W_(t,a,b,fi=0.3,fo=0.25): return fade_window(t,a,b,fi,fo)
_cc={}
def EC(k,e,l,**kw):
    if k not in _cc: _cc[k]=emoji_card(e,l,**kw)
    return _cc[k]
def pop(fr,t,ts,img,x,y,a=1.0,sc=1.0):
    if t<ts-0.02: return
    paste_center(fr,img,x,y,alpha=a*clamp((t-ts)/0.12),scale=bout((t-ts)/0.4)*sc)
def win(t,k0,k1): # scene window from start of k0 to start of next scene (k1 start)
    return S(k0)-0.35<=t<=S(k1)-0.05
# ---------- art ----------
_kid={}
def kidney(d=300,col=(196,84,84)):
    if d in _kid: return _kid[d]
    im=Image.new('RGBA',(d,d),(0,0,0,0)); g=ImageDraw.Draw(im)
    g.ellipse([d*0.12,d*0.05,d*0.88,d*0.95],fill=col)
    g.ellipse([d*0.58,d*0.36,d*1.02,d*0.64],fill=(0,0,0,0))
    m=Image.new('L',(d,d),255); ImageDraw.Draw(m).ellipse([d*0.62,d*0.36,d*1.05,d*0.64],fill=0)
    im.putalpha(Image.composite(im.getchannel('A'),Image.new('L',(d,d),0),m))
    g=ImageDraw.Draw(im); g.ellipse([d*0.24,d*0.16,d*0.42,d*0.34],fill=(230,140,140))
    g.line([(d*0.62,d*0.5),(d*0.85,d*0.5),(d*0.95,d*0.95)],fill=(250,226,150),width=int(d*0.06))
    _kid[d]=im; return im
def kcard(label,size=150,w=300,h=320):
    k=('kc',label,w)
    if k in _cc: return _cc[k]
    c=rrect(w,h,48,WHITE); e=kidney(size+20)
    c.alpha_composite(e,((w-e.width)//2,22))
    tx=text_img(label,50,INK)
    if tx.width>w-24: tx=tx.resize((w-24,int(tx.height*(w-24)/tx.width)),Image.LANCZOS)
    c.alpha_composite(tx,((w-tx.width)//2,h-tx.height-30))
    _cc[k]=shadowed(c,r=16,off=9,op=50); return _cc[k]
def neq(d=160,col=INK):
    im=Image.new('RGBA',(d,d),(0,0,0,0)); g=ImageDraw.Draw(im); w=int(d*0.09)
    g.line([(d*0.15,d*0.38),(d*0.85,d*0.38)],fill=col,width=w); g.line([(d*0.15,d*0.62),(d*0.85,d*0.62)],fill=col,width=w)
    g.line([(d*0.68,d*0.12),(d*0.32,d*0.88)],fill=RED,width=w); return im
def gauge(p,mark,w=860,h=170):
    """kidney-function bar (low -> high, right-to-left reading), start-threshold marker at fraction mark"""
    im=Image.new('RGBA',(w,h),(0,0,0,0)); g=ImageDraw.Draw(im)
    bw=int((w-40)*p)
    for x in range(bw):
        q=x/(w-40); col=(int(229-(229-47)*q),int(72+(168-72)*q),int(77+(79-77)*q))
        g.line([(20+x,60),(20+x,110)],fill=col)
    g.rounded_rectangle([20,60,w-20,110],radius=25,outline=(16,48,63,120),width=3)
    if p>=mark:
        mx=20+int((w-40)*mark); g.line([(mx,30),(mx,140)],fill=INK,width=8)
        g.polygon([(mx-18,20),(mx+18,20),(mx,44)],fill=INK)
    return shadowed(im,r=10,off=5,op=40)
# ---------- scenes ----------
def s_intro(fr,t):
    if not win(t,'t0','k0'): return
    a=W_(t,S('t0')-0.35,S('k0'))
    head(fr,t,S('t0'),S('k0'),[("פורסיגה או ג'ארדיאנס",INK),('מה עדיף?',BLUE)],y=230,size=92)
    pop(fr,t,S('t0')+0.05,pill(FX,'פורסיגה'),W/2+210,820,a)
    pop(fr,t,S('t0')+0.7,pill(JD,"ג'ארדיאנס"),W/2-210,820,a)
    if t>S('t1'): paste_center(fr,text_img('?',170,CORAL),W/2,600,alpha=a,scale=bout((t-S('t1'))/0.4))
    popchip(fr,t,S('t2'),S('k0'),C('how','איך הן פועלות?',size=60,bg=(225,236,252)),W/2,1150)
def s_kidney(fr,t):
    if not win(t,'k0','k2'): return
    a=W_(t,S('k0')-0.35,S('k2'))
    head(fr,t,S('k0'),S('k2'),[('בכל כליה',INK)],y=240)
    pop(fr,t,S('k0')+0.1,kidney(520),W/2,800,a)
    popchip(fr,t,S('k1'),S('k2'),C('mil','כמיליון נפרונים',size=64,bg=BLUE,fg=WHITE),W/2,1170)
def s_filter(fr,t):
    if not win(t,'k2','g0'): return
    a=W_(t,S('k2')-0.35,S('g0'))
    head(fr,t,S('k2'),S('g0'),[('נפרון',BLUE)],y=200)
    paste_center(fr,nephron(t-S('k2'),0.0,w=900,h=980),W/2,820,alpha=a*clamp((t-S('k2')+0.2)/0.4),scale=0.92)
    popchip(fr,t,S('k2'),S('k5'),C('pk','פקעית = מסנן',size=54),W/2-210,420)
    popchip(fr,t,S('k5'),S('k7'),C('pass','מים, מלחים, גלוקוז',size=52,bg=(255,244,214)),W/2+130,1190)
    popchip(fr,t,S('k6'),S('k7'),C('tub','צינורית',size=50,bg=(255,240,200)),W/2-250,1050)
    popchip(fr,t,S('k7'),S('g0'),C('stay','תאי דם וחלבונים נשארים',size=50,bg=(255,236,236)),W/2,1190)
def s_sglt(fr,t):
    if not win(t,'g0','b0'): return
    a=W_(t,S('g0')-0.35,S('b0'))
    head(fr,t,S('g0'),S('b0'),[('הגלוקוז חוזר לדם',GREEN)],y=200)
    paste_center(fr,nephron(t-S('g0')+3,0.0),W/2,820,alpha=a,scale=0.92)
    if t>S('g3'):
        popchip(fr,t,S('g3'),S('b0'),C('sg','SGLT2',size=64,bg=BLUE,fg=WHITE),W/2+260,1240)
    popchip(fr,t,S('g1'),S('g3'),C('most','רוב הגלוקוז',size=54,bg=(255,244,214)),W/2+250,1240)
def s_block(fr,t):
    if not win(t,'b0','s0'): return
    a=W_(t,S('b0')-0.35,S('s0'))
    head(fr,t,S('b0'),S('b3'),[('חוסמות את SGLT2',RED)],y=180,size=84)
    blk=eout((t-S('b2'))/0.6)
    paste_center(fr,nephron(t-S('b0')+5,blk),W/2,900,alpha=a,scale=0.88)
    pop(fr,t,S('b0'),pill(FX,'פורסיגה',w=260,h=118),W/2+200,330,a)
    pop(fr,t,S('b1'),pill(JD,"ג'ארדיאנס",w=260,h=118),W/2-200,330,a)
    popchip(fr,t,S('b3'),S('b5'),C('urine','גלוקוז יוצא בשתן',size=56,bg=(255,244,214)),W/2,1300)
    popchip(fr,t,S('b5'),S('s0'),C('wna','יותר מים ונתרן בשתן',size=56,bg=(225,236,252)),W/2,1300)
def s_sugar(fr,t):
    if not win(t,'s0','h0'): return
    a=W_(t,S('s0')-0.35,S('h0'))
    head(fr,t,S('s0'),S('h0'),[('סוכרת סוג 2',INK)],y=240)
    pop(fr,t,S('s1'),EC('bs','🩸','הסוכר יורד',size=150,w=330,h=320),W/2+190,760,a)
    pop(fr,t,S('s2'),kcard('תפקוד נמוך',w=330),W/2-190,760,a)
    popchip(fr,t,S('s3'),S('h0'),C('weak','ההשפעה על הסוכר חלשה יותר',size=50,bg=(255,236,236)),W/2,1100)
def s_heart(fr,t):
    if not win(t,'h0','d0'): return
    a=W_(t,S('h0')-0.35,S('d0'))
    head(fr,t,S('h0'),S('d0'),[('לא רק סוכר',GREEN)],y=230)
    pop(fr,t,S('h3'),EC('hf','❤️','אי ספיקת לב',size=150,w=340,h=320),W/2+190,700,a)
    popchip(fr,t,S('h5'),S('d0'),C('hosp','פחות אשפוזים',size=44,bg=GREEN,fg=WHITE),W/2+200,915)
    pop(fr,t,S('h6'),kcard('מחלת כליות',w=340),W/2-190,700,a)
    popchip(fr,t,S('h7'),S('d0'),C('slow','מאטות התקדמות',size=44,bg=GREEN,fg=WHITE),W/2-200,990)
    popchip(fr,t,S('h8'),S('d0'),C('nodm','גם בלי סוכרת',size=64,bg=BLUE,fg=WHITE),W/2,1130)
def s_diff(fr,t):
    if not win(t,'d0','m0'): return
    a=W_(t,S('d0')-0.35,S('m0'))
    head(fr,t,S('d0'),S('m0'),[('אז במה הן שונות?',INK)],y=230)
    ph1=S('d5')
    if t<ph1:
        fo=clamp((ph1-t)/0.25)
        pop(fr,t,S('d1'),EC('mol','🧪','מולקולות שונות',size=140,w=330,h=310),W/2+190,720,a*fo)
        pop(fr,t,S('d2'),EC('stu','📊','מחקרים נפרדים',size=140,w=330,h=310),W/2-190,720,a*fo)
        popchip(fr,t,S('d4'),ph1,C('plc','כל אחת מול פלצבו',size=56,bg=(225,236,252)),W/2,1000)
    else:
        pop(fr,t,ph1,neq(260),W/2,720,a)
        popchip(fr,t,S('d6'),S('m0'),C('pct','לא משווים אחוזים בין מחקרים',size=50,bg=(255,236,236)),W/2,960)
        popchip(fr,t,S('d8'),S('m0'),C('best','לא הוכח שאחת טובה יותר לכולם',size=50,bg=INK,fg=WHITE),W/2,1110)
def s_dose(fr,t):
    if not win(t,'m0','n0'): return
    a=W_(t,S('m0')-0.35,S('n0'))
    head(fr,t,S('m0'),S('n0'),[('גם העלונים שונים',INK)],y=230)
    pop(fr,t,S('m0'),emoji('📄',130),W/2,420,a)
    pop(fr,t,S('m1'),pill(FX,'פורסיגה',w=260,h=118),W/2+210,640,a)
    popchip(fr,t,S('m2'),S('n0'),C('fx10','10 מ"ג ביום',size=56,bg=WHITE),W/2+210,820)
    pop(fr,t,S('m3'),pill(JD,"ג'ארדיאנס",w=260,h=118),W/2-210,640,a)
    popchip(fr,t,S('m4'),S('n0'),C('jd10','התחלה: 10 מ"ג',size=56,bg=WHITE),W/2-210,820)
    popchip(fr,t,S('m6'),S('n0'),C('jd25','עד 25 מ"ג',size=56,bg=(225,240,230)),W/2-210,960)
    popchip(fr,t,S('m6'),S('n0'),C('jd25b','בסוכרת סוג 2',size=44,bg=WHITE),W/2-210,1060)
    popchip(fr,t,S('m8'),S('n0'),C('cond','אם נסבלת ותפקוד הכליות מאפשר',size=46,bg=(255,244,214)),W/2,1200)
def s_hfdose(fr,t):
    if not win(t,'n0','e0'): return
    a=W_(t,S('n0')-0.35,S('e0'))
    head(fr,t,S('n0'),S('e0'),[('לב וכליות',INK)],y=230)
    pop(fr,t,S('n0'),EC('hf2','❤️','אי ספיקת לב',size=140,w=330,h=310),W/2+190,700,a)
    pop(fr,t,S('n1'),kcard('מחלת כליות',w=330),W/2-190,700,a)
    popchip(fr,t,S('n3'),S('e0'),C('ten','10 מ"ג לשתיהן',size=66,bg=BLUE,fg=WHITE),W/2,960)
    popchip(fr,t,S('n4'),S('e0'),C('more','יותר ≠ טוב יותר',size=60,bg=RED,fg=WHITE),W/2,1100)
def s_thr(fr,t):
    if not win(t,'e0','r0'): return
    a=W_(t,S('e0')-0.35,S('r0'))
    head(fr,t,S('e0'),S('r0'),[('סף תפקוד כליות',INK),('להתחלת הטיפול',BLUE)],y=210,size=88)
    p=eout((t-S('e1'))/0.8)
    if t>S('e1'): paste_center(fr,gauge(p,0.22),W/2,720,alpha=a)
    if t>S('e1')+0.6:
        paste_center(fr,text_img('נמוך',44,RED),W/2+360,820,alpha=a); paste_center(fr,text_img('גבוה',44,GREEN),W/2-360,820,alpha=a)
    popchip(fr,t,S('e3'),S('r0'),C('only','להתחלה בלבד',size=58,bg=(255,244,214)),W/2,960)
    pop(fr,t,S('e5'),EC('wrld','🌍','עלון מקומי',size=130,w=300,h=290),W/2,1170,a)
def s_risk(fr,t):
    if not win(t,'r0','f0'): return
    a=W_(t,S('r0')-0.35,S('f0'))
    head(fr,t,S('r0'),S('f0'),[('סיכונים',RED)],y=230)
    pop(fr,t,S('r2'),EC('fng','🦠','זיהום פטרייתי',size=140,w=320,h=310),W/2+190,680,a)
    pop(fr,t,S('r4'),EC('dry','💧','התייבשות',size=140,w=320,h=310),W/2-190,680,a)
    if t>S('r5'):
        popchip(fr,t,S('r5'),S('f0'),C('dka','קטואצידוזיס',size=66,bg=RED,fg=WHITE),W/2,960)
        popchip(fr,t,S('r7'),S('f0'),C('acid','הצטברות חומצות בדם',size=52,bg=(255,236,236)),W/2,1100)
def s_fact(fr,t):
    if not win(t,'f0','c0'): return
    a=W_(t,S('f0')-0.35,S('c0'))
    head(fr,t,S('f0'),S('c0'),[('מה חשוב?',INK)],y=240)
    popchip(fr,t,S('f0'),S('c0'),C('tol','סבילות',size=62),W/2,620)
    popchip(fr,t,S('f1'),S('c0'),C('oth','תרופות אחרות',size=62),W/2,800)
    popchip(fr,t,S('f2'),S('c0'),C('pt','המצב של האדם',size=62),W/2,980)
def s_doc(fr,t):
    if not win(t,'c0','c4'): return
    a=W_(t,S('c0')-0.35,S('c4'))
    head(fr,t,S('c0'),S('c4'),[('הרופא בוחר',BLUE),('לפי המטרה',INK)],y=210,size=88)
    pop(fr,t,S('c1'),EC('g1','🩸','סוכר',size=120,w=260,h=270),W/2+300,700,a)
    pop(fr,t,S('c1')+0.4,EC('g2','❤️','לב',size=120,w=260,h=270),W/2,700,a)
    pop(fr,t,S('c1')+0.8,kcard('כליות',size=110,w=260,h=270),W/2-300,700,a)
    popchip(fr,t,S('c2'),S('c4'),C('lab','בדיקות ועלון מקומי',size=54,bg=(225,236,252)),W/2,960)
    popchip(fr,t,S('c3'),S('c4'),C('price','מחיר וזמינות',size=54,bg=(255,244,214)),W/2,1100)
def s_warn(fr,t):
    if not (S('c4')-0.35<=t<=VO_END+0.4): return
    a=W_(t,S('c4')-0.35,VO_END+0.4)
    pop(fr,t,S('c4'),emoji('🚫',260),W/2,640,a)
    popchip(fr,t,S('c4')+0.1,VO_END+0.4,C('self','לא מחליפים תרופה',size=68,bg=RED,fg=WHITE),W/2,920)
    popchip(fr,t,S('c4')+0.5,VO_END+0.4,C('self2','או מינון בעצמכם',size=60,bg=WHITE),W/2,1060)
def s_end(fr,t):
    a0=VO_END+0.35
    if t<a0: return
    scene_cta(fr,t,a0,[('שמרו את הסרטון',92,a0+0.3),('ושלחו למי',80,a0+1.2),("שמקבל פורסיגה או ג'ארדיאנס",64,a0+1.7)],a0+1.2)
SCENES=(s_intro,s_kidney,s_filter,s_sglt,s_block,s_sugar,s_heart,s_diff,s_dose,s_hfdose,s_thr,s_risk,s_fact,s_doc,s_warn,s_end)
def render_frame(t):
    fr=BG.copy()
    for s in SCENES: s(fr,t)
    if t<VO_END+0.3: captions(fr,t,CH)
    return fr
if __name__=='__main__': main(render_frame,DUR)
