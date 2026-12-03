import sys,cv2,numpy as np
# usage: unplaster.py in out dx,dy x1,y1 x2,y2 ... ; dx,dy = offset to a clean skin source patch
im=cv2.imread(sys.argv[1]); dx,dy=[int(v) for v in sys.argv[3].split(',')]
pts=np.array([[int(v) for v in p.split(',')] for p in sys.argv[4:]],np.int32)
m=np.zeros(im.shape[:2],np.uint8); cv2.fillPoly(m,[pts],255); m=cv2.dilate(m,np.ones((9,9),np.uint8))
r=cv2.inpaint(im,m,9,cv2.INPAINT_TELEA).astype(np.float32)
# texture: high-frequency detail from source patch shifted by (dx,dy)
M=np.float32([[1,0,dx],[0,1,dy]]); src=cv2.warpAffine(im,M,(im.shape[1],im.shape[0]),borderMode=cv2.BORDER_REFLECT).astype(np.float32)
hf=src-cv2.GaussianBlur(src,(0,0),4)
mm=cv2.GaussianBlur(m,(0,0),3)[...,None]/255.0
out=r+hf*mm
cv2.imwrite(sys.argv[2],np.clip(out,0,255).astype(np.uint8),[cv2.IMWRITE_JPEG_QUALITY,93])
