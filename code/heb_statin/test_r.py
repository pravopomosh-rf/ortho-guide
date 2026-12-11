import sys,json; sys.path.insert(0,'/home/user/heb/lib')
import overlay, spec
segs=json.load(open('segs.json'))['segs']
overlay.render('/home/user/heb/orig/src/HE_src_08_statin_RU.mp4',spec.items,segs,157.44,'test_step.mp4',step=int(sys.argv[1]) if len(sys.argv)>1 else 60,t_from=float(sys.argv[2]) if len(sys.argv)>2 else 0)
