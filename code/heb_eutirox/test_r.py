import sys,spec,overlay as O,subprocess,json
step=int(sys.argv[1]) if len(sys.argv)>1 else 30
O.render(spec.SRC,spec.items,spec.segs,spec.SG['dur'],'/home/user/heb/eu_comp/test_steps.mp4',S=1.5,step=step)
