import json,sys,cv2
sys.path.insert(0,'/home/user/heb/lib')
import overlay as O
D='/home/user/heb/eu_comp/'
SRC='/home/user/heb/orig/src/HE_src_13_eutiroks_RU.mp4'
TR={t['id']:t for t in json.load(open(D+'tracks.json'))}
SG=json.load(open(D+'segs.json')); segs=SG['segs']
cap=cv2.VideoCapture(SRC)
def frame(t):
    cap.set(cv2.CAP_PROP_POS_MSEC,t*1000); ok,f=cap.read(); return f
def B(i): return TR[i]['box']
def T(i): return TR[i]['t0'],TR[i]['t1']
def R(b,p=6,pb=None):
    x,y,w,h=b; pb=p if pb is None else pb; return [x-p,y-p,x+w+p,y+h+pb]
def det(i,t=None,box=None):
    b=box or B(i); t=TR[i]['ta'] if t is None else t
    return O.analyze(frame(t),dict(box=list(b)))
NAVY=[16,20,40]; GREEN=[16,118,98]; ORANGE=[232,138,40]; RED=[204,40,62]; PURPLE=[112,72,222]; PINK=[245,90,110]; YEL=[250,210,110]
items=[]
def add(**kw): items.append(kw)
def single(i,he,t0=None,t1=None,**kw):
    a,b=T(i); d=dict(t0=a if t0 is None else t0,t1=b if t1 is None else t1,box=B(i),he=he,ta=TR[i]['ta']); d.update(kw); items.append(d)
def head(ids,he,t0,t1,ty,size=44,acc=GREEN,rx=677,extra=(),pb=22,**kw):
    rr=[R(B(i),10,pb) for i in ids]+list(extra)
    add(kind='rich',t0=t0,t1=t1,he=he,rects=rr,rx=rx,ty=ty,size=size,color=NAVY,accent=acc,maxw=630,gap=0.92,**kw)
import numpy as np
def ff(i,t=None,d=8):
    b=B(i); t=TR[i]['ta'] if t is None else t
    f=frame(t); g=cv2.GaussianBlur(f,(3,3),0)
    x,y,w,h=b; m=np.zeros((f.shape[0]+2,f.shape[1]+2),np.uint8)
    cv2.floodFill(g,m,(max(0,x-4),y+h//2),0,(d,)*3,(d,)*3,4|cv2.FLOODFILL_MASK_ONLY|(255<<8))
    ys,xs=np.nonzero(m[1:-1,1:-1])
    if len(xs)>200000: return None
    return [int(xs.min()),int(ys.min()),int(xs.max())+1,int(ys.max())+1]
def olc(pb,t):
    f=frame(t); x0,y0,x1,y1=pb; xm=(x0+x1)//2
    px=np.concatenate([f[y0-3:y0,xm-60:xm+60].reshape(-1,3),f[y1:y1+3,xm-60:xm+60].reshape(-1,3)]).astype(float)
    sat=px.max(1)-px.min(1); px=px[sat>=np.percentile(sat,70)]
    return [int(v) for v in np.median(px,0)[::-1]]
def bar(ids,he,t0=None,t1=None,ta=None,acc=None,sub=None,pb=None,ol=False,**kw):
    """replace a whole pill/card: detect pbox, redraw opaque with HE"""
    i=ids[0]; m=det(i,ta)
    if pb is None:
        pb=ff(i,ta)
        if pb is None:
            pb=m.get('pbox',R(B(i),8))
            for j in ids[1:]:
                mj=det(j,ta); q=mj.get('pbox',R(B(j),6)); pb=[min(pb[0],q[0]),min(pb[1],q[1]),max(pb[2],q[2]),max(pb[3],q[3])]
            pb=[pb[0]-4,pb[1]-4,pb[2]+4,pb[3]+5]
    a=min(T(j)[0] for j in ids) if t0 is None else t0; b=max(T(j)[1] for j in ids) if t1 is None else t1
    bg=m.get('pillc',[255,255,255]); col=m.get('color',NAVY)
    hh=pb[3]-pb[1]
    d=dict(kind='rich',t0=a,t1=b,he=he,rects=[[pb[0]-2,pb[1]-2,pb[2]+2,pb[3]+2]],cx=(pb[0]+pb[2])/2,cy=(pb[1]+pb[3])/2,
           size=kw.pop('size',min(26,(B(i)[3])*0.95)),color=col,accent=acc or col,bg=bg,minw=pb[2]-pb[0],minh=hh,pady=3,radius=min(12,hh/2-1),align='r' if pb[2]-pb[0]>300 else 'c',maxw=pb[2]-pb[0]-34,padx=16 if pb[2]-pb[0]>300 else 12)
    if sub: d.update(sub=sub)
    d['ta']=TR[i]['ta'] if ta is None else ta
    if ol:
        t=TR[i]['ta'] if ta is None else ta
        d.update(ol=olc(pb,t),bg=[255,255,255]); pb2=[pb[0]-4,pb[1]-4,pb[2]+4,pb[3]+4]
        d.update(rects=[[pb2[0]-1,pb2[1]-1,pb2[2]+1,pb2[3]+1]],minw=pb2[2]-pb2[0],minh=pb2[3]-pb2[1],cx=(pb2[0]+pb2[2])/2,cy=(pb2[1]+pb2[3])/2,color=NAVY)
    d.update(kw); items.append(d); return pb
def txt(ids,he,t0=None,t1=None,rx=None,cy=None,ty=None,col=None,acc=None,size=None,sub=None,p=4,**kw):
    rr=[R(B(i),p) for i in ids]
    a=min(T(j)[0] for j in ids) if t0 is None else t0; b=max(T(j)[1] for j in ids) if t1 is None else t1
    if col is None: col=det(ids[0]).get('color',NAVY)
    x1=max(r[2] for r in rr)-p
    d=dict(kind='rich',t0=a,t1=b,he=he,rects=rr,size=size or B(ids[0])[3]*1.0,color=col,accent=acc or col,maxw=kw.pop('maxw',600))
    if 'cx' not in kw: d['rx']=x1 if rx is None else rx
    if ty is not None: d['ty']=ty
    else: d['cy']=cy if cy is not None else (min(r[1] for r in rr)+max(r[3] for r in rr))/2
    if sub: d.update(sub=sub)
    d.setdefault('dil',2); d['ta']=TR[ids[-1]]['ta']; d.update(kw); items.append(d)

# ---------- top label (scene) + handle + credit ----------
SC=[(0.0,9.45,'לוקחים שנים · בלוטת התריס · חלק 1'),(9.55,19.25,'איך זה עובד · תחליף הורמון'),(19.35,28.9,'ברקמות · מ-T4 ל-T3'),
    (28.95,39.95,'איך לוקחים'),(40.0,48.25,'מה מפריע לספיגה'),(48.35,57.7,'עוד מפריעים'),(57.75,66.7,'מעקב · בדיקת TSH'),
    (66.75,76.7,'עודף הורמון'),(76.75,88.75,'חשוב לדעת'),(88.8,96.65,'דחוף'),(96.7,106.6,'סיכום · חלק 1')]
for a,b,he in SC:
    xs=[TR[i]['box'][0]+TR[i]['box'][2] for i in TR if TR[i]['box'][1]<190 and TR[i]['box'][1]>140 and TR[i]['box'][0]<300 and TR[i]['t0']<b and TR[i]['t1']>a]
    x1=max(xs+[200])+10
    add(kind='rich',t0=a,t1=b,he=he,rects=[[32,142,min(x1,470),187]],lx=40,cy=165,size=15,color=GREEN,weight='Bold',bg=[236,241,239,240],padx=9,pady=5,radius=5)
single(0,'@kokorinne2005')
CR='אנטומיה תלת־ממדית: Z-Anatomy ו-BodyParts3D, CC BY-SA 4.0 (עם שינויים)'
for i in (3,80,111): single(i,CR,maxw=430)

# ---------- A 0-9.4 ----------
single(4,'יוטירוקס',maxw=210); single(2,'לבותירוקסין',maxw=210)
head([15,16],'מה הוא עושה [בתוך הגוף?]',4.1,9.4,ty=284,size=46)
bar([9,10],'בלוטת התריס',t0=1.4,t1=9.35,ta=6.0,size=22,sub='החלק הקדמי של הצוואר',subr=0.62)
bar([21],'ואיפה [המלכודת]',acc=PINK,ta=8.0)
bar([25],'לוקחים שנים, לפעמים כל החיים',ta=8.8,ol=True,size=24)
# ---------- B 9.6-19.2 ----------
head([33,34],'מחליף הורמון\n[שחסר]',9.6,19.2,ty=194,size=46,acc=ORANGE)
bar([37],'ההורמון שלכם חסר',ta=12.5,size=20)
bar([49],'גם אחרי הסרה מלאה של הבלוטה',t0=13.4,t1=19.1,ta=17.0,ol=True,size=23)
bar([50],'[T4] סינתטי = כמו התירוקסין שלנו',acc=ORANGE,ta=17.5)
bar([45,46],'T4 מהכדור',sub='עובר בדם לרקמות',ta=17.0,size=22)
# ---------- C 19.4-28.9 ----------
head([57,59],'ה-T4 הופך\n[ל-T3 הפעיל]',19.4,28.9,ty=194,size=46)
bar([62,63],'אנזים ברקמות',sub='מסיר אטום יוד אחד',ta=23.0,size=20)
bar([67],'סכמה, לא בקנה מידה',ta=26.0,size=15)
txt([68],'גרעין התא',t1=28.8,cx=374,size=19,col=NAVY,notrack=1)
bar([71],'איברים אחרים',ta=27.5); bar([73],'לב',ta=27.5); bar([74],'חילוף חומרים',ta=27.5)
# ---------- D 28.9-39.8 ----------
head([78,81,82],'[על קיבה ריקה,]\nעם מים',28.9,39.9,ty=196,size=48)
bar([85],'קיבה',ta=30.5,size=24)
bar([92,93],'המעי הדק',sub='כאן ההורמון נספג לדם',ta=36.0,size=22)
txt([89,91,95,96,97,99],'[30-60 דק׳] לפני ארוחת הבוקר',t0=31.8,t1=39.8,rx=660,cy=791,size=22,col=NAVY,acc=GREEN,maxw=280)
bar([100,101],'בערב: [לשקול עם הרופא]',sub='לפחות 3 שעות אחרי האוכל',acc=YEL,ta=37.0,size=21,subc=[225,230,240])
# ---------- E 40-48.2 ----------
head([109,106],'קפה, [סידן,]\n[ברזל]',40.1,48.2,ty=194,size=48,acc=RED)
bar([114],'סידן • ברזל',ta=43.0,size=21)
txt([110],'קפה: [לא יחד עם הכדור]',rx=657,size=24,col=NAVY,acc=RED,maxw=500)
txt([116,117],'סידן וברזל: הפרדה של',rx=657,ty=848,size=23,col=[255,255,255],sub='4 שעות לפחות',subc=YEL,subr=1.0,subw='Bold',maxw=440)
bar([119,120],'תוסף משולב',sub='ההורמון נספג פחות',ta=47.0,size=22)
# ---------- F 48.4-57.6 ----------
head([124,127],'בדקו שילובים\n[עם הרופא]',48.4,57.6,ty=194,size=48)
def chip(i,he,rx,ta,box=None):
    m=det(i,ta,box); pb=m.get('pbox',R(box or B(i),6)); bg=m.get('pillc',GREEN)
    a,b=T(i)
    add(kind='rich',t0=a,t1=b,he=he,rects=[pb],rx=rx,cy=(pb[1]+pb[3])/2,size=21,color=[255,255,255],bg=bg,padx=10,pady=3,radius=4,minh=pb[3]-pb[1])
SOY=[58,488,60,26]; TR[900]=dict(id=900,t0=49.0,t1=57.5,ta=52.0,box=SOY)
for i,he in ((125,'סותרי חומצה'),(130,'אומפרזול'),(137,'סיבים תזונתיים'),(900,'סויה')): bar([i],he,ta=52.0,size=21,color=[255,255,255],radius=6)
txt([128],'קושרים את ההורמון',rx=352,size=17,col=[60,66,80])
txt([131,132,136],'משנה את חומציות\nהקיבה',rx=676,ty=403,size=17,col=[60,66,80],gap=0.95)
txt([133],'עלולה להפריע לספיגה',rx=352,size=17,col=[60,66,80])
txt([138],'הרבה מדי עלול להפריע',rx=676,size=17,col=[60,66,80])
txt([143],'אל תוציאו [מזון בריא] מהתפריט',rx=657,size=22,col=NAVY,acc=GREEN,maxw=520)
bar([141],'שלחו למי שלוקח יוטירוקס',ta=56.0,size=22)
bar([144],'תרופות: [אל תפסיקו לבד]',acc=PINK,ta=57.0,size=23)
# ---------- G 57.8-66.6 ----------
TR[901]=dict(id=901,t0=57.9,t1=66.6,ta=62.0,box=B(150)); TR[902]=dict(id=902,t0=66.7,t1=76.6,ta=72.0,box=B(150))
head([148,901],'[TSH] אחרי שינוי\nהמינון',57.8,66.6,ty=194,size=46,acc=PURPLE,pb=12)
bar([149],'בתת פעילות ראשונית של בלוטת התריס',ta=62.0,ol=True,size=20)
bar([154],'TSH',ta=63.0,size=18)
txt([157],'שבועות',rx=640,size=34,col=NAVY,maxw=260)
txt([158],'בדרך כלל אחרי שינוי מינון',rx=640,size=18,col=[70,76,90],maxw=300)
bar([161,162],'החלפתם יצרן?',sub='דברו עם הרופא על בדיקת מעקב',ta=65.0,size=22,subc=YEL)
# ---------- H 66.9-76.6 ----------
head([168,902],'עודף: [הלב]\n[והעצמות]',66.9,76.6,ty=192,size=48,acc=RED)
txt([169],'דפיקות לב, הפרעות קצב',rx=665,size=24,col=NAVY,maxw=520)
bar([174,175],'לאורך זמן: סיכון לפרפור פרוזדורים',ta=75.0,ol=True,size=22,sub='במיוחד אצל מבוגרים')
txt([178,179],'אובדן מסת עצם',rx=520,ty=734,size=24,col=NAVY,sub='במיוחד אחרי גיל המעבר',maxw=290)
# ---------- I 76.8-88.7 ----------
head([184,183,197],'לא נועד [להרזיה]',76.8,88.7,ty=196,size=52,acc=RED)
txt([189,191],'היריון: [מיד לרופא]',rx=650,ty=466,size=26,col=NAVY,acc=PURPLE,sub='הצורך בהורמון עולה לעיתים קרובות',subr=0.72,maxw=560)
bar([196],'אל תשנו את הטיפול [בעצמכם]',acc=PINK,ta=87.5,size=24)
# ---------- J 88.9-96.6 ----------
head([204,202,200,212,213,214,215],'התקשרו [למד"א]\nאם יש:',88.9,96.6,ty=192,size=50,acc=RED)
txt([203],'כאב בחזה',rx=650,size=28,col=NAVY); txt([206],'עילפון',rx=650,size=28,col=NAVY); txt([207],'קוצר נשימה משמעותי',rx=650,size=27,col=NAVY,maxw=560)
txt([209],'101',rx=None,cx=360,size=70,col=[255,255,255],weight='Black')
txt([210],'מגן דוד אדום',cx=360,size=24,col=[255,255,255])
# ---------- K 96.7-106.6 ----------
head([217,218],'שלחו\n[להורים]',96.7,106.6,ty=208,size=52,pb=6)
bar([223,224],'אם הם לוקחים',ta=104.0,ol=True,size=24,sub='יוטירוקס או אלטרוקסין',subr=0.8)
for i in (229,233,237): txt([i],'הבא · חלק 2',rx=640,size=19,col=GREEN)
txt([230,231],'תת פעילות תת-קלינית של בלוטת התריס',rx=650,ty=527,size=29,col=NAVY,sub='האם צריך לטפל?',subr=0.75,maxw=570)
bar([234],'עקבו',ta=105.0,size=28)
txt([236],'\u200e@kokorinne2005 · כדי לא לפספס',cx=360,size=22,col=NAVY,maxw=520)

# ---------- follow camera drift on 3D scenes ----------
def track(it,step=0.1):
    x0,y0,x1,y1=[min(r[0] for r in it['rects']),min(r[1] for r in it['rects']),max(r[2] for r in it['rects']),max(r[3] for r in it['rects'])]
    x0,y0=max(0,x0),max(0,y0)
    tpl=frame(it['ta'])[y0:y1,x0:x1]; pad=90
    pts=[]; t=it['t0']
    while t<=it['t1']+1e-6:
        g=frame(t); X0,Y0=max(0,x0-pad),max(0,y0-pad); reg=g[Y0:min(1280,y1+pad),X0:min(720,x1+pad)]
        r=cv2.matchTemplate(reg,tpl,cv2.TM_CCOEFF_NORMED); _,mx,_,ml=cv2.minMaxLoc(r)
        pts.append((t,ml[0]+X0-x0,ml[1]+Y0-y0,mx)); t+=step
    good=[p for p in pts if p[3]>0.8]
    if not good or max(abs(p[1])+abs(p[2]) for p in good)<=1: return [it]
    out=[]
    for k,(t,dx,dy,sc) in enumerate(pts):
        if sc<=0.8:
            near=min(good,key=lambda p:abs(p[0]-t)); dx,dy=near[1],near[2]
        c=dict(it); c['t0']=t; c['t1']=min(it['t1'],t+step); c['rects']=[[r[0]+dx,r[1]+dy,r[2]+dx,r[3]+dy] for r in it['rects']]
        for kk in ('cx','rx','lx'):
            if kk in c: c[kk]=c[kk]+dx
        for kk in ('cy','ty'):
            if kk in c: c[kk]=c[kk]+dy
        c['ext']=0.0; c['fade']=0.001
        out.append(c)
    out[0].update(exti=0.15,fin=0.2); out[-1].update(exto=0.15,fout=0.2)
    return out
new=[]
for it in items:
    if it.get('kind')=='rich' and 'ta' in it and it['t0']<48.3 and it['t1']-it['t0']>0.5 and not it.get('notrack'):
        tr=track(it); 
        if len(tr)>1: print('track',it['he'][:18],len(tr))
        new+=tr
    else: new.append(it)
items[:]=new

# fix 'cx' items: rich uses cx when no rx/lx
for it in items:
    if it.get('kind')=='rich' and it.get('rx',0) is None: it.pop('rx')

# ---------- captions (output-time chunks -> source time) ----------
LINES=[l.split(' ',1)[1] for l in open('/home/user/heb/eu_he/script_he_draft.txt',encoding='utf-8') if l[:1].isdigit()]
CAPS=[t for t in TR.values() if (t['box'][1]>=940 and t['id']<900) or t['id'] in (194,195)]
def chunks(s,n=27):
    import math
    k=math.ceil(len(s)/n); tgt=len(s)/k; out=[];cur=''
    for w in s.split():
        if cur and len(out)<k-1 and (len(cur)+1+len(w)>n or abs(len(cur)-tgt)<abs(len(cur)+1+len(w)-tgt)): out.append(cur);cur=w
        else: cur=(cur+' '+w).strip()
    if cur: out.append(cur)
    return out
hs,he=SG['hs'],SG['he']; dur=SG['dur']
cap_items=[]
for k,s in enumerate(LINES):
    ch=chunks(s); L=sum(len(c) for c in ch); t=hs[k]
    for j,c in enumerate(ch):
        t2=t+(he[k]-hs[k])*len(c)/L
        cap_items.append([t,t2,c]); t=t2
for j in range(len(cap_items)):
    cap_items[j][1]=cap_items[j+1][0] if j+1<len(cap_items) else dur
cap_items[0][0]=0
for o0,o1,c in cap_items:
    s0=O.src_t(o0,segs); s1=O.src_t(o1,segs)
    ov=[t['box'] for t in CAPS if t['t0']<s1+0.15 and t['t1']>s0-0.15]
    if ov:
        x0=min(b[0] for b in ov)-16; y0=min(b[1] for b in ov)-10; x1=max(b[0]+b[2] for b in ov)+16; y1=max(b[1]+b[3] for b in ov)+10
    else: x0,y0,x1,y1=130,942,590,1000
    x0=min(x0,360-150); x1=max(x1,360+150)
    w=max(x1-360,360-x0)
    items.append(dict(kind='cap',t0=s0,t1=s1,he=c,rects=[[360-w-6,y0-6,360+w+6,y1+8]],cx=360,cy=(y0+y1)/2,size=24,color=[22,26,42],
      bg=[255,255,255],minw=2*w,minh=y1-y0,padx=16,pady=6,radius=13,align='c',maxw=600,ext=0.0,fade=0.001))
json.dump(cap_items,open(D+'cap_chunks.json','w'),ensure_ascii=False)
