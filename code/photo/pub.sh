#!/bin/bash
# usage: pub.sh TOPIC PAGE VER   (expects $P/TOPIC_{L}_final.mp4 for L in ru he ar en)
set -e
T=$1; PAGE=$2; VER=$3
SITE=/tmp/claude-0/-home-claude-ortho-guide/c73ad900-a3b3-52ec-bf9b-47e41b97e7af/scratchpad/site
P=/tmp/claude-0/w/photo; OUT=$P/pub_$T; mkdir -p $OUT/video/c $OUT/video/t
for L in ru he ar en; do
  f=$P/${T}_${L}_final.mp4
  ffmpeg -v error -y -i $f -c:v libx264 -preset medium -crf 30 -maxrate 450k -bufsize 900k -pix_fmt yuv420p -c:a aac -b:a 96k -movflags +faststart $OUT/video/${T}_$L.mp4
  ffmpeg -v error -y -ss 4 -i $OUT/video/${T}_$L.mp4 -frames:v 1 -vf scale=720:1280 -q:v 4 $OUT/video/c/${T}_$L.jpg
  ffmpeg -v error -y -ss 4 -i $OUT/video/${T}_$L.mp4 -frames:v 1 -vf "crop=1080:810:0:300,scale=800:600" -q:v 4 $OUT/video/t/${T}_$L.jpg
done
cd $SITE
git fetch -q origin main && git rebase -q origin/main
for L in ru he ar en; do for f in video/${T}_$L.mp4 video/c/${T}_$L.jpg video/t/${T}_$L.jpg; do
  h=$(git hash-object -w $OUT/$f); git update-index --add --cacheinfo 100644,$h,$f; git update-index --skip-worktree $f; done; done
python3 - "$T" "$VER" "$OUT" <<'PY'
import json,subprocess,re,sys,glob
T,VER,OUT=sys.argv[1:4]
pages=[p for p in glob.glob('ops/*.html')+['index.html'] if f'{T}_ru.mp4' in open(p,encoding='utf8').read()]
for p in pages:
    s=open(p,encoding='utf8').read()
    s2=re.sub(r'(video/(?:c/|t/)?%s_(?:ru|he|ar|en)\.(?:mp4|jpg))(\?v=[0-9a-z]+)?'%re.escape(T),r'\1?v=%s'%VER,s)
    if s2!=s: open(p,'w',encoding='utf8').write(s2); print('bumped',p)
v=json.load(open('media/vmeta.json'))
for L in ['ru','he','ar','en']:
    d=float(subprocess.check_output(['ffprobe','-v','error','-show_entries','format=duration','-of','csv=p=0',f'{OUT}/video/{T}_{L}.mp4']).decode())
    sec=int(round(d)); ds=f'{sec//60}:{sec%60:02d}'
    for page,pv in v.items():
        e=pv.get(L) or {}
        for x in e.get('all',[])+([e['main']] if e.get('main') else []):
            if x.get('f')==f'video/{T}_{L}.mp4': x['d']=ds; x['s']=sec
json.dump(v,open('media/vmeta.json','w'),ensure_ascii=False,indent=0)
PY
git add -u ops index.html media/vmeta.json 2>/dev/null || true
git status --short | head -20
