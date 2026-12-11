# usage: det_track.py video out.json [fps]
import sys,json,cv2,numpy as np
from rapidocr_onnxruntime import RapidOCR
eng=RapidOCR()
src,out=sys.argv[1],sys.argv[2]; sf=float(sys.argv[3]) if len(sys.argv)>3 else 10
cap=cv2.VideoCapture(src); fps=cap.get(5); step=max(1,int(round(fps/sf)))
dets=[];i=0
while True:
    ok,f=cap.read()
    if not ok: break
    if i%step==0:
        res,_=eng(f,use_det=True,use_cls=False,use_rec=False)
        res=[r for r in (res or [])]
        bs=[]
        for b in (res or []):
            bb=b[0] if isinstance(b[1],str) else b; p=np.array(bb).astype(int); x0,y0=p.min(0); x1,y1=p.max(0)
            bs.append([int(x0),int(y0),int(x1),int(y1)])
        dets.append([round(i/fps,3),bs])
    i+=1
json.dump(dets,open(out,'w'))
print('frames',len(dets))
