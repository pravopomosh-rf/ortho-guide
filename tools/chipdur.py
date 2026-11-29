#!/usr/bin/env python3
# chipdur.py ROOT PAGE VB — обновить длительность «▶ Видео · m:ss» в карточках главной для ops/PAGE ×4 по video/VB_L.mp4
import sys,re,subprocess
R,page,vb=sys.argv[1:4];p=R+'/index.html';s=open(p).read()
for L in ['ru','he','ar','en']:
  d=float(subprocess.check_output(['ffprobe','-v','error','-show_entries','format=duration','-of','csv=p=0',f'{R}/video/{vb}_{L}.mp4']));dd='%d:%02d'%(int(round(d))//60,int(round(d))%60)
  pat=re.compile(r'(<a class="pc vd" href="ops/%s#lang=%s">.*?<span class="chip v">[^<]*?· )(\d+:\d\d)(</span>)'%(re.escape(page),L))
  s,n=pat.subn(lambda m:m.group(1)+dd+m.group(3),s);print(L,dd,n)
open(p,'w').write(s)
