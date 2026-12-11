"""Detect text-like boxes in a 720x1280 reel frame (no recognition)."""
import cv2, numpy as np
def boxes(bgr, scale=1.0):
    g=cv2.cvtColor(bgr,cv2.COLOR_BGR2GRAY)
    grad=cv2.morphologyEx(g,cv2.MORPH_GRADIENT,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(3,3)))
    _,bw=cv2.threshold(grad,0,255,cv2.THRESH_BINARY|cv2.THRESH_OTSU)
    bw=cv2.morphologyEx(bw,cv2.MORPH_CLOSE,cv2.getStructuringElement(cv2.MORPH_RECT,(9,1)))
    n,lab,st,_=cv2.connectedComponentsWithStats(bw,8)
    out=[]
    for i in range(1,n):
        x,y,w,h,a=st[i]
        if h<7 or h>48 or w<14: continue
        r=a/float(w*h)
        if r<0.3: continue
        # text: many vertical edges
        roi=grad[y:y+h,x:x+w]
        if (roi>60).mean()<0.15: continue
        out.append((x,y,w,h))
    return out
