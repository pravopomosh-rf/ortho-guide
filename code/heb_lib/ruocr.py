import pytesseract,cv2,numpy as np,re
CY=re.compile('[А-Яа-яЁё]{2,}')
def _o(img,sc):
    d=pytesseract.image_to_data(img,lang='rus+eng',config='--psm 11',output_type=pytesseract.Output.DICT)
    r=[]
    for i,t in enumerate(d['text']):
        t=t.strip()
        if not t or float(d['conf'][i])<55: continue
        r.append((t,int(d['left'][i]/sc),int(d['top'][i]/sc),int(d['width'][i]/sc),int(d['height'][i]/sc)))
    return r
def words(bgr,sc=3):
    g=cv2.cvtColor(bgr,cv2.COLOR_BGR2GRAY)
    g=cv2.resize(g,None,fx=sc,fy=sc,interpolation=cv2.INTER_CUBIC)
    res=[]
    for img in (g,255-g):
        res+=_o(img,sc)
    hsv=cv2.cvtColor(cv2.resize(bgr,None,fx=sc,fy=sc,interpolation=cv2.INTER_CUBIC),cv2.COLOR_BGR2HSV)
    for m in ((hsv[:,:,2]>190)&(hsv[:,:,1]<70),(hsv[:,:,2]<80)):
        res+=_o(255-m.astype(np.uint8)*255,sc)
    # dedupe by overlap
    out=[]
    for w in res:
        t,x,y,ww,hh=w
        if not (CY.search(t) or re.search(r'\d',t)): continue
        dup=False
        for j,o in enumerate(out):
            ox,oy,ow,oh=o[1:]
            ix=max(0,min(x+ww,ox+ow)-max(x,ox)); iy=max(0,min(y+hh,oy+oh)-max(y,oy))
            if ix*iy>0.4*min(ww*hh,ow*oh):
                dup=True
                if ww*hh>ow*oh: out[j]=w
                break
        if not dup: out.append(w)
    return out
