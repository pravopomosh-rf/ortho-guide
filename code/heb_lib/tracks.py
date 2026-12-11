# usage: tracks.py video det.json tracks.json sheetprefix
import sys,json,cv2,numpy as np
from PIL import Image,ImageDraw,ImageFont
src,dj,out,pref=sys.argv[1:5]
D=json.load(open(dj))
def iou(a,b):
    ix=max(0,min(a[2],b[2])-max(a[0],b[0])); iy=max(0,min(a[3],b[3])-max(a[1],b[1]))
    i=ix*iy; u=(a[2]-a[0])*(a[3]-a[1])+(b[2]-b[0])*(b[3]-b[1])-i
    return i/u if u>0 else 0
T=[]  # each: boxes list [(t,box)]
dt=D[1][0]-D[0][0]
for t,bs in D:
    for b in bs:
        best=None;bi=0.45
        for tr in T:
            lt,lb=tr['b'][-1]
            if t-lt>0.55 or lt==t: continue
            v=iou(lb,b)
            if v>bi: bi=v;best=tr
        if best: best['b'].append((t,b))
        else: T.append({'b':[(t,b)]})
items=[]
for tr in T:
    ts=[t for t,_ in tr['b']]
    if len(ts)<3: continue
    B=np.array([b for _,b in tr['b']])
    # use the late-life box (after animation settles): median of last 70%
    k=max(1,int(len(B)*0.3)); M=np.median(B[k:],axis=0).astype(int)
    U=[int(B[:,0].min()),int(B[:,1].min()),int(B[:,2].max()),int(B[:,3].max())]
    items.append({'t0':ts[0],'t1':ts[-1]+dt,'box':[int(M[0]),int(M[1]),int(M[2]-M[0]),int(M[3]-M[1])],'ubox':U,'ta':ts[int(len(ts)*0.6)]})
items.sort(key=lambda x:(round(x['t0']),x['box'][1]))
# merge items: same place, consecutive (gap<0.6), similar box
merged=[]
for it in items:
    for m in merged:
        if m['t1']>=it['t0']-0.6 and m['t0']<=it['t0'] and iou([m['box'][0],m['box'][1],m['box'][0]+m['box'][2],m['box'][1]+m['box'][3]],[it['box'][0],it['box'][1],it['box'][0]+it['box'][2],it['box'][1]+it['box'][3]])>0.6:
            m['t1']=max(m['t1'],it['t1']); break
    else: merged.append(it)
for i,it in enumerate(merged): it['id']=i
json.dump(merged,open(out,'w'),ensure_ascii=False,indent=0)
print('items',len(merged))
# crop sheets: each crop with id label, 2 columns
cap=cv2.VideoCapture(src)
F=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf',18)
rows=[]
for it in merged:
    cap.set(cv2.CAP_PROP_POS_MSEC,it['ta']*1000); ok,f=cap.read()
    x,y,w,h=it['box']; pad=6
    c=f[max(0,y-pad):y+h+pad,max(0,x-pad):x+w+pad]
    c=cv2.cvtColor(c,cv2.COLOR_BGR2RGB); im=Image.fromarray(c)
    sc=min(1.6,560/max(1,im.width)); im=im.resize((int(im.width*sc),int(im.height*sc)))
    rows.append((it,im))
per=26; n=0
for s in range(0,len(rows),per):
    chunk=rows[s:s+per]; Hh=sum(max(im.height,24)+8 for _,im in chunk)+10
    sh=Image.new('RGB',(760,Hh),(255,255,255)); d=ImageDraw.Draw(sh); y=5
    for it,im in chunk:
        d.text((4,y),f"{it['id']} {it['t0']:.1f}-{it['t1']:.1f}",font=F,fill=(200,0,0))
        sh.paste(im,(190,y)); y+=max(im.height,24)+8
    sh.save(f'{pref}_{n}.png'); n+=1
print('sheets',n)
