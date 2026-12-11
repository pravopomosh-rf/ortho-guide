"""Hebrew overlay over an existing RU reel.
items: list of dict(t0,t1 src seconds; box=[x,y,w,h] src px; he; kind text|chip|head; optional color, pill, size, anchor)
segs: list of (o0,o1,s0,s1) output->source piecewise linear map
"""
import sys,json,subprocess,math,re
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont
FONT='/home/user/heb/fonts/Rubik.ttf'
_fc={}
def font(size,w='Bold'):
    k=(size,w)
    if k not in _fc:
        f=ImageFont.truetype(FONT,size,layout_engine=ImageFont.Layout.RAQM); f.set_variation_by_name(w); _fc[k]=f
    return _fc[k]
def med(px): return np.median(px.reshape(-1,3),axis=0) if px.size else np.array([0,0,0])
def ring(img,x,y,w,h,d,t=3):
    H,W=img.shape[:2]
    x0,y0,x1,y1=max(0,x-d-t),max(0,y-d-t),min(W,x+w+d+t),min(H,y+h+d+t)
    a=img[y0:y1,x0:x1].astype(float); m=np.ones(a.shape[:2],bool)
    m[max(0,y-d-y0):min(y1,y+h+d)-y0, max(0,x-d-x0):min(x1,x+w+d)-x0]=False
    return a[m]
def analyze(frame,it):
    """detect pill bbox and colors on a representative src frame (BGR)"""
    x,y,w,h=it['box']; img=frame
    near=med(ring(img,x,y,w,h,4)); far=med(ring(img,x,y,w,h,int(h*1.6)+6))
    pill=np.linalg.norm(near-far)>45 and it.get('pill',True)
    bb=[x,y,x+w,y+h]
    if pill:
        H,W=img.shape[:2]
        def close(seg): return np.linalg.norm(med(seg.astype(float))-near)<40
        for _ in range(int(h*3)):
            if bb[0]>0 and close(img[bb[1]:bb[3],bb[0]-1:bb[0]]): bb[0]-=1
            else: break
        for _ in range(int(h*3)):
            if bb[2]<W and close(img[bb[1]:bb[3],bb[2]:bb[2]+1]): bb[2]+=1
            else: break
        for _ in range(int(h*1.5)):
            if bb[1]>0 and close(img[bb[1]-1:bb[1],bb[0]+h:bb[2]-h]): bb[1]-=1
            else: break
        for _ in range(int(h*1.5)):
            if bb[3]<H and close(img[bb[3]:bb[3]+1,bb[0]+h:bb[2]-h]): bb[3]+=1
            else: break
    inner=img[y:y+h,x:x+w].reshape(-1,3).astype(float)
    bgc=near
    dist=np.linalg.norm(inner-bgc,axis=1)
    txt=inner[dist>np.percentile(dist,85)] if len(inner) else inner
    tc=med(txt)
    it.setdefault('color',[int(v) for v in tc[::-1]])
    if pill: it.setdefault('pillc',[int(v) for v in near[::-1]]); it['pbox']=[int(v) for v in bb]
    return it
HEB=re.compile('[\u0590-\u05FF]')
def he_img(s,size,color,w='Bold'):
    f=font(size,w); d='rtl' if HEB.search(s) else 'ltr'
    asc,desc=f.getmetrics()
    bb=f.getbbox(s,direction=d)
    im=Image.new('RGBA',(bb[2]-bb[0]+6,asc+desc+6),(0,0,0,0))
    ImageDraw.Draw(im).text((3-bb[0],3),s,font=f,fill=tuple(color),direction=d)
    return im
def multi_img(lines,size,color,w='Bold',gap=1.18):
    ims=[he_img(l,size,color,w) for l in lines]
    W=max(i.width for i in ims); lh=int(size*gap)
    out=Image.new('RGBA',(W,lh*(len(ims)-1)+ims[-1].height),(0,0,0,0))
    for k,i in enumerate(ims): out.alpha_composite(i,((W-i.width)//2,k*lh))
    return out
def group_img(markup,size,plainc,pillc,pillfg,w='Bold',S=1.0):
    """markup: text with [pill] segments, logical order; returns RGBA laid out RTL"""
    segs=[];
    for m in re.finditer(r'\[([^\]]*)\]|([^\[]+)',markup):
        if m.group(1) is not None: segs.append((m.group(1),True))
        elif m.group(2).strip(): segs.append((m.group(2).strip(),False))
    ims=[]
    for t,p in segs:
        im=he_img(t,size,pillfg if p else plainc,w)
        if p:
            ph=int(size*1.42); padx=int(size*0.42)
            pim=Image.new('RGBA',(im.width+2*padx,ph),(0,0,0,0))
            ImageDraw.Draw(pim).rounded_rectangle([0,0,pim.width-1,ph-1],radius=int(ph*0.32),fill=tuple(pillc)+(255,))
            pim.alpha_composite(im,(padx,(ph-im.height)//2+int(size*0.02)))
            im=pim
        ims.append(im)
    gap=int(size*0.32); H=max(i.height for i in ims); Wt=sum(i.width for i in ims)+gap*(len(ims)-1)
    out=Image.new('RGBA',(Wt,H),(0,0,0,0)); x=Wt
    rtl=bool(HEB.search(markup))
    if not rtl: x=0
    for i in ims:
        if rtl: x-=i.width; out.alpha_composite(i,(x,(H-i.height)//2)); x-=gap
        else: out.alpha_composite(i,(x,(H-i.height)//2)); x+=i.width+gap
    return out
def rich_img(it,S):
    size=int(it['size']*S); col=tuple(it.get('color',[18,22,38])); acc=tuple(it.get('accent',[20,120,100])); w=it.get('weight','Bold')
    maxw=it.get('maxw',640)*S
    while True:
        lines=[]
        for ln in it['he'].split('\n'):
            segs=[(m.group(1),True) if m.group(1) is not None else (m.group(2),False) for m in re.finditer(r'\[([^\]]*)\]|([^\[]+)',ln)]
            ims=[he_img(t.strip(),size,acc if a else col,w) for t,a in segs if t.strip()]
            gap=int(size*0.26); Wt=sum(i.width for i in ims)+gap*(len(ims)-1); H=max(i.height for i in ims)
            o=Image.new('RGBA',(Wt,H),(0,0,0,0)); x=Wt
            for i in ims: x-=i.width; o.alpha_composite(i,(x,(H-i.height)//2)); x-=gap
            lines.append(o)
        if it.get('sub'):
            for sl in it['sub'].split('\n'): lines.append(he_img(sl,int(size*it.get('subr',0.66)),tuple(it.get('subc',[95,105,120])),it.get('subw','Medium')))
        W=max(l.width for l in lines)
        if W<=maxw or size<10: break
        size=int(size*0.94)
    al=it.get('align','r'); ys=[]; y=0
    for k,l in enumerate(lines):
        ys.append(y); y+=int(l.height*it.get('gap',0.98))
    Ht=ys[-1]+lines[-1].height
    out=Image.new('RGBA',(W,Ht),(0,0,0,0))
    for k,l in enumerate(lines):
        x=W-l.width if al=='r' else ((W-l.width)//2 if al=='c' else 0)
        out.alpha_composite(l,(x,ys[k]))
    if it.get('bg'):
        px=int(it.get('padx',14)*S); py=int(it.get('pady',8)*S)
        bw=out.width+2*px; bh=out.height+2*py
        if it.get('minw'): bw=max(bw,int(it['minw']*S))
        if it.get('minh'): bh=max(bh,int(it['minh']*S))
        b=Image.new('RGBA',(bw,bh),(0,0,0,0)); bg=tuple(it['bg']); bg=bg if len(bg)==4 else bg+(255,)
        if it.get('ol'): ImageDraw.Draw(b).rounded_rectangle([0,0,bw-1,bh-1],radius=int(it.get('radius',10)*S),fill=bg,outline=tuple(it['ol'])+(255,),width=max(2,int(it.get('olw',1.6)*S)))
        else: ImageDraw.Draw(b).rounded_rectangle([0,0,bw-1,bh-1],radius=int(it.get('radius',10)*S),fill=bg)
        if it.get('bar'): ImageDraw.Draw(b).rounded_rectangle([bw-int(5*S),0,bw-1,bh-1],radius=int(2*S),fill=tuple(it['bar'])+(255,))
        b.alpha_composite(out,((bw-out.width)//2 if al=='c' or it.get('minw') is None else bw-px-out.width,(bh-out.height)//2)); out=b
    return out
def build_label(it,S):
    """returns RGBA image (output px) and center"""
    if it.get('kind') in ('rich','cap'):
        im=rich_img(it,S)
        if 'rx' in it: cx=it['rx']*S-im.width/2
        elif 'lx' in it: cx=it['lx']*S+im.width/2
        else: cx=it.get('cx',360)*S
        if 'ty' in it: cy=it['ty']*S+im.height/2
        else: cy=it['cy']*S
        return im,cx,cy
    x,y,w,h=it['box']
    size=int(it.get('size',h*1.42)*S)
    maxw=it.get('maxw',max(w*1.3,h*4))*S
    he=it['he']
    while True:
        if it.get('kind')=='group':
            im=group_img(he,size,it['color'],it.get('pillc',[240,120,90]),it.get('pillfg',[20,24,40]),it.get('weight','Bold'))
        elif '\n' in he:
            im=multi_img(he.split('\n'),size,it['color'],it.get('weight','Bold'))
        else:
            im=he_img(he,size,it['color'],it.get('weight','Bold'))
        if im.width<=maxw or size<10: break
        size=int(size*0.93)
    if it.get('kind')=='group':
        x0,y0,x1,y1=it['ubox']; cx=(x0+x1)/2*S; cy=(y0+y1)/2*S
        if 'cx' in it: cx=it['cx']*S
        return im,cx,cy
    if 'pbox' in it and it.get('kind')!='block':
        px0,py0,px1,py1=it['pbox']; ph=(py1-py0)*S; padx=max((px1-px0-w)/2,h*0.5)*S
        r=int(ph/2) if it.get('round',True) else int(ph*0.25)
        pw=int(im.width+2*padx); pim=Image.new('RGBA',(pw,int(ph)),(0,0,0,0))
        ImageDraw.Draw(pim).rounded_rectangle([0,0,pw-1,int(ph)-1],radius=min(r,int(ph/2)),fill=tuple(it['pillc']) if len(it['pillc'])==4 else tuple(it['pillc'])+(255,))
        pim.alpha_composite(im,((pw-im.width)//2,(int(ph)-im.height)//2))
        cx=(px0+px1)/2*S; cy=(py0+py1)/2*S; im=pim
    else:
        cx=(x+w/2)*S; cy=(y+h/2)*S
    a=it.get('anchor','c')
    if a=='l': cx=(it['pbox'][0] if 'pbox' in it else x)*S+im.width/2
    if a=='r': cx=((it['pbox'][2] if 'pbox' in it else x+w))*S-im.width/2
    if 'cx' in it: cx=it['cx']*S
    if 'cy' in it: cy=it['cy']*S
    return im,cx,cy
def src_t(t,segs):
    for o0,o1,s0,s1 in segs:
        if t<o1 or (o0,o1,s0,s1)==segs[-1]:
            u=0 if o1==o0 else min(1,max(0,(t-o0)/(o1-o0))); return s0+u*(s1-s0)
def render(src,items,segs,dur,out,wav=None,S=1.5,ext=0.15,fade=0.2,t_from=0,t_to=None,step=1):
    cap=cv2.VideoCapture(src); fps=cap.get(cv2.CAP_PROP_FPS); W=int(cap.get(3));H=int(cap.get(4))
    OW,OH=int(W*S),int(H*S)
    # analyze items at mid-frame
    for it in items:
        if it.get('_an'): continue
        tm=it.get('ta',(it['t0']+it['t1'])/2); cap.set(cv2.CAP_PROP_POS_MSEC,tm*1000); ok,f=cap.read()
        if ok:
            if it.get('kind')=='group':
                ms=[analyze(f,dict(box=b)) for b in it['boxes']]
                pm=[m for m in ms if 'pbox' in m]; pl=[m for m in ms if 'pbox' not in m]
                if pm: it.setdefault('pillc',pm[0]['pillc']); it.setdefault('pillfg',pm[0]['color'])
                if pl: it.setdefault('color',pl[0]['color'])
                else: it.setdefault('color',[255,255,255])
                rr=[m.get('pbox',[m['box'][0],m['box'][1],m['box'][0]+m['box'][2],m['box'][1]+m['box'][3]]) for m in ms]
                ub=[min(r[0] for r in rr),min(r[1] for r in rr),max(r[2] for r in rr),max(r[3] for r in rr)]
                ex=it.get('gx',12)
                it['rects']=rr+[[ub[0]-ex,ub[1]-4,ub[2]+ex,ub[3]+4]]+[list(r) for r in it.get('xr',[])]
                it['ubox']=[min(r[0] for r in rr),min(r[1] for r in rr),max(r[2] for r in rr),max(r[3] for r in rr)]
                hs=sorted(b[3] for b in it['boxes']); it.setdefault('size',hs[len(hs)//2]*1.2)
                it['box']=[it['ubox'][0],it['ubox'][1],it['ubox'][2]-it['ubox'][0],it['ubox'][3]-it['ubox'][1]]
                it.setdefault('maxw',680)
            elif it.get('kind') in ('rich','cap'):
                it.setdefault('rects',[])
            elif it.get('kind')=='block':
                it.setdefault('color',[150,165,200]); it['rects']=[it['mask']]
            else:
                analyze(f,it)
                if it.get('xr_single'): it['rects']=[it.get('pbox',[it['box'][0],it['box'][1],it['box'][0]+it['box'][2],it['box'][1]+it['box'][3]])]+it['xr_single']
        it['_an']=1
        it['_img']=None
    cap.set(cv2.CAP_PROP_POS_FRAMES,0); cur=-1; frame=None
    cmd=['ffmpeg','-y','-v','error','-f','rawvideo','-pix_fmt','rgb24','-s',f'{OW}x{OH}','-r','30','-i','-']
    if wav: cmd+=['-i',wav,'-c:a','aac','-b:a','192k','-shortest']
    cmd+=['-c:v','libx264','-crf','18','-preset','medium','-pix_fmt','yuv420p','-movflags','+faststart',out]
    p=subprocess.Popen(cmd,stdin=subprocess.PIPE)
    t_to=dur if t_to is None else t_to
    n=int(round((t_to-t_from)*30))
    for i in range(0,n,step):
        t=t_from+i/30; st=src_t(t,segs); fi=min(int(st*fps+1e-6),int(cap.get(7))-1)
        if fi<cur: cap.set(cv2.CAP_PROP_POS_FRAMES,fi); cur=fi-1
        while cur<fi:
            ok,f=cap.read(); cur+=1
            if ok: frame=f
        img=frame.copy()
        act=[it for it in items if it['t0']-it.get('exti',it.get('ext',ext))<=st<=it['t1']+it.get('exto',it.get('ext',ext))]
        if act:
            m=np.zeros(img.shape[:2],np.uint8)
            for it in act:
                rr=it.get('rects') or [it.get('pbox',[it['box'][0],it['box'][1],it['box'][0]+it['box'][2],it['box'][1]+it['box'][3]])]
                d=it.get('dil',4)
                for x0,y0,x1,y1 in rr: cv2.rectangle(m,(x0-d,y0-d),(x1+d,y1+d),255,-1)
            img=cv2.inpaint(img,m,5,cv2.INPAINT_TELEA)
        img=cv2.resize(img,(OW,OH),interpolation=cv2.INTER_LANCZOS4)
        pim=Image.fromarray(cv2.cvtColor(img,cv2.COLOR_BGR2RGB)).convert('RGBA')
        for it in act:
            fd=it.get('fade',fade); fi=it.get('fin',fd); fo=it.get('fout',fd); a=min(1,max(0,(st-it['t0'])/fi+0.5))*min(1,max(0,(it['t1']-st)/fo+0.5))
            if a<=0.01: continue
            if it['_img'] is None: it['_img']=build_label(it,S)
            im,cx,cy=it['_img']
            if a<0.999:
                im=im.copy(); al=np.array(im.split()[3]).astype(float)*a; im.putalpha(Image.fromarray(al.astype(np.uint8)))
            pim.alpha_composite(im,(int(cx-im.width/2),int(cy-im.height/2)))
        p.stdin.write(pim.convert('RGB').tobytes())
    p.stdin.close(); p.wait()
