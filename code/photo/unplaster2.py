import sys,cv2,numpy as np
# usage: unplaster2.py in out sx1,sy1,sx2,sy2(skin ref box) x1,y1 x2,y2 ... (polygon around plaster)
im=cv2.imread(sys.argv[1]); lab=cv2.cvtColor(im,cv2.COLOR_BGR2LAB).astype(np.float32)
sx1,sy1,sx2,sy2=[int(v) for v in sys.argv[3].split(',')]
args=[a for a in sys.argv[4:] if not a.startswith('dx:')]
dx=int([a for a in sys.argv if a.startswith('dx:')][0][3:]) if any(a.startswith('dx:') for a in sys.argv) else 70
pts=np.array([[int(v) for v in p.split(',')] for p in args],np.int32)
poly=np.zeros(im.shape[:2],np.uint8); cv2.fillPoly(poly,[pts],255)
skin=lab[sy1:sy2,sx1:sx2].reshape(-1,3); sm=skin.mean(0); ss=skin.std(0)
# plaster pixels: inside polygon and chroma closer to neutral than skin, and not blue background
a=lab[...,1]-128; b=lab[...,2]-128
chroma=np.sqrt(a*a+b*b); skin_chroma=np.sqrt((sm[1]-128)**2+(sm[2]-128)**2)
pl=((poly>0)&(chroma<skin_chroma*float(__import__('os').environ.get('CH','0.85')))&(b>-6)).astype(np.uint8)*255
pl=cv2.morphologyEx(pl,cv2.MORPH_CLOSE,np.ones((5,5),np.uint8)); pl=cv2.dilate(pl,np.ones((3,3),np.uint8))
w=cv2.GaussianBlur(pl,(0,0),2.5)/255.0
Lp=lab[...,0][pl>0]; mL=Lp.mean() if Lp.size else sm[0]
new=lab.copy()
new[...,0]=sm[0]+(lab[...,0]-mL)*0.8
new[...,1]=sm[1]+(lab[...,1]-lab[...,1][pl>0].mean())*0.5 if Lp.size else sm[1]
new[...,2]=sm[2]+(lab[...,2]-lab[...,2][pl>0].mean())*0.5 if Lp.size else sm[2]
out=lab*(1-w[...,None])+new*w[...,None]
res=cv2.cvtColor(np.clip(out,0,255).astype(np.uint8),cv2.COLOR_LAB2BGR)
res=res.astype(np.float32)
mk=cv2.dilate(pl,np.ones((9,9),np.uint8))
sk=((lab[...,2]-128)>-4).astype(np.float32)
sm2=cv2.GaussianBlur(res*sk[...,None],(0,0),5)/np.maximum(cv2.GaussianBlur(sk,(0,0),5)[...,None],1e-3)
M=np.float32([[1,0,dx],[0,1,0]]); src=cv2.warpAffine(im,M,(im.shape[1],im.shape[0]),borderMode=cv2.BORDER_REFLECT).astype(np.float32)
hf=src-cv2.GaussianBlur(src,(0,0),3)
w2=cv2.GaussianBlur(mk,(0,0),3)[...,None]/255.0
res=res*(1-w2)+(sm2+hf)*w2
res=np.clip(res,0,255).astype(np.uint8)
cv2.imwrite(sys.argv[2],res,[cv2.IMWRITE_JPEG_QUALITY,93]); print('plaster px',int((pl>0).sum()))
