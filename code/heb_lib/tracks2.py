# usage: tracks2.py video det.json tracks.json sheetprefix  (content-aware split)
import sys,json,cv2,numpy as np
from PIL import Image,ImageDraw,ImageFont
src,dj,out,pref=sys.argv[1:5]
D=json.load(open(dj)); dt=D[1][0]-D[0][0]
def iou(a,b):
    ix=max(0,min(a[2],b[2])-max(a[0],b[0])); iy=max(0,min(a[3],b[3])-max(a[1],b[1]))
    i=ix*iy; u=(a[2]-a[0])*(a[3]-a[1])+(b[2]-b[0])*(b[3]-b[1])-i
    return i/u if u>0 else 0
cap=cv2.VideoCapture(src); fps=cap.get(5)
times={round(t,3) for t,_ in D}
T=[]
fi=0; Dm={round(t,3):bs for t,bs in D}
def sig(g,b):
    x0,y0,x1,y1=b; c=g[max(0,y0):y1,max(0,x0):x1]
    if c.size==0: return None
    c=cv2.resize(c,(64,12)).astype(float); c-=c.mean(); n=np.linalg.norm(c)+1e-6
    return c/n
while True:
    ok,f=cap.read()
    if not ok: break
    t=round(fi/fps,3); fi+=1
    if t not in Dm: continue
    g=cv2.cvtColor(f,cv2.COLOR_BGR2GRAY)
    for b in Dm[t]:
        s=sig(g,b)
        best=None;bi=0.45
        for tr in T:
            lt,lb,ls=tr['b'][-1]
            if t-lt>0.55 or lt==t: continue
            v=iou(lb,b)
            if v>bi:
                # content check
                if s is not None and ls is not None and (s*ls).sum()<0.55 and abs((b[2]-b[0])-(lb[2]-lb[0]))>4: continue
                bi=v;best=tr
        if best: best['b'].append((t,b,s))
        else: T.append({'b':[(t,b,s)]})
items=[]
for tr in T:
    ts=[t for t,_,_ in tr['b']]
    if len(ts)<3: continue
    B=np.array([b for _,b,_ in tr['b']])
    k=max(1,int(len(B)*0.3)); M=np.median(B[k:],axis=0).astype(int)
    items.append({'t0':ts[0],'t1':ts[-1]+dt,'box':[int(M[0]),int(M[1]),int(M[2]-M[0]),int(M[3]-M[1])],'ta':ts[int(len(ts)*0.6)]})
items.sort(key=lambda x:(round(x['t0'],1),x['box'][1],x['box'][0]))
for i,it in enumerate(items): it['id']=i
json.dump(items,open(out,'w'),ensure_ascii=False,indent=0)
print('items',len(items))
F=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf',18)
rows=[]
for it in items:
    cap.set(cv2.CAP_PROP_POS_MSEC,it['ta']*1000); ok,f=cap.read()
    x,y,w,h=it['box']; pad=5
    c=cv2.cvtColor(f[max(0,y-pad):y+h+pad,max(0,x-pad):x+w+pad],cv2.COLOR_BGR2RGB); im=Image.fromarray(c)
    sc=min(1.3,540/max(1,im.width)); im=im.resize((max(1,int(im.width*sc)),max(1,int(im.height*sc))))
    rows.append((it,im))
per=30; n=0
for s in range(0,len(rows),per):
    chunk=rows[s:s+per]; Hh=sum(max(im.height,22)+6 for _,im in chunk)+10
    sh=Image.new('RGB',(800,Hh),(255,255,255)); d=ImageDraw.Draw(sh); y=5
    for it,im in chunk:
        x,yy,w,h=it['box']
        d.text((4,y),f"{it['id']} {it['t0']:.1f}-{it['t1']:.1f} y{yy} x{x}",font=F,fill=(200,0,0))
        sh.paste(im,(250,y)); y+=max(im.height,22)+6
    sh.save(f'{pref}_{n}.png'); n+=1
print('sheets',n)
