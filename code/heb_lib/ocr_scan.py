# usage: python3 ocr_scan.py video.mp4 out.json fps
import sys,json,cv2,pytesseract,re,numpy as np
from multiprocessing import Pool
CY=re.compile('[А-Яа-яЁё0-9]')
def lines_of(img,sc):
    d=pytesseract.image_to_data(img,lang='rus+eng',config='--psm 11',output_type=pytesseract.Output.DICT)
    L={}
    for i,t in enumerate(d['text']):
        t=t.strip()
        if not t or float(d['conf'][i])<50: continue
        k=(d['block_num'][i],d['par_num'][i],d['line_num'][i])
        x,y,w,h=d['left'][i],d['top'][i],d['width'][i],d['height'][i]
        L.setdefault(k,[]).append((x,y,w,h,t,float(d['conf'][i])))
    out=[]
    for k,ws in L.items():
        ws.sort()
        txt=' '.join(w[4] for w in ws)
        if not CY.search(txt): continue
        x0=min(w[0] for w in ws);y0=min(w[1] for w in ws);x1=max(w[0]+w[2] for w in ws);y1=max(w[1]+w[3] for w in ws)
        out.append([txt,int(x0/sc),int(y0/sc),int((x1-x0)/sc),int((y1-y0)/sc),round(sum(w[5] for w in ws)/len(ws))])
    return out
def job(a):
    path,t=a
    cap=cv2.VideoCapture(path);cap.set(cv2.CAP_PROP_POS_MSEC,t*1000);ok,f=cap.read()
    if not ok: return t,[]
    sc=3
    g=cv2.resize(cv2.cvtColor(f,cv2.COLOR_BGR2GRAY),None,fx=sc,fy=sc,interpolation=cv2.INTER_CUBIC)
    res=lines_of(g,sc)+lines_of(255-g,sc)
    # dedupe
    out=[]
    for r in res:
        dup=False
        for j,o in enumerate(out):
            ix=max(0,min(r[1]+r[3],o[1]+o[3])-max(r[1],o[1]));iy=max(0,min(r[2]+r[4],o[2]+o[4])-max(r[2],o[2]))
            if ix*iy>0.5*min(r[3]*r[4],o[3]*o[4]):
                dup=True
                if len(r[0])>len(o[0]): out[j]=r
                break
        if not dup: out.append(r)
    return t,out
if __name__=='__main__':
    p,o,fps=sys.argv[1],sys.argv[2],float(sys.argv[3])
    cap=cv2.VideoCapture(p);n=cap.get(cv2.CAP_PROP_FRAME_COUNT)/cap.get(cv2.CAP_PROP_FPS)
    ts=[round(i/fps,2) for i in range(int(n*fps))]
    with Pool(4) as pl: R=pl.map(job,[(p,t) for t in ts])
    json.dump({str(t):r for t,r in R},open(o,'w'),ensure_ascii=False)
    print('done',len(R))
