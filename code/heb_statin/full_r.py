import sys,json; sys.path.insert(0,'/home/user/heb/lib')
import overlay, spec
segs=json.load(open('segs.json'))['segs']
overlay.render('/home/user/heb/orig/src/HE_src_08_statin_RU.mp4',spec.items,segs,157.44,'statin_HE_v1.mp4',wav='vo_final.wav')
print('done')
