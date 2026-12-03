#!/bin/bash
# usage: pub_swell.sh  (expects swell_{ru_v5,he_v4,ar_v4,en_v4}.mp4)
set -e
SITE=/tmp/claude-0/-home-claude-ortho-guide/c73ad900-a3b3-52ec-bf9b-47e41b97e7af/scratchpad/site
P=/tmp/claude-0/w/photo
OUT=$P/pub; mkdir -p $OUT/video/c $OUT/video/t
declare -A SRC=([ru]=swell_ru_v5.mp4 [he]=swell_he_v4.mp4 [ar]=swell_ar_v4.mp4 [en]=swell_en_v4.mp4)
for L in ru he ar en; do
  f=$P/${SRC[$L]}
  ffmpeg -v error -y -i $f -c:v libx264 -preset medium -crf 30 -maxrate 450k -bufsize 900k -pix_fmt yuv420p -c:a aac -b:a 96k -movflags +faststart $OUT/video/swell_$L.mp4
  ffmpeg -v error -y -ss 4 -i $OUT/video/swell_$L.mp4 -frames:v 1 -vf scale=720:1280 -q:v 4 $OUT/video/c/swell_$L.jpg
  ffmpeg -v error -y -ss 4 -i $OUT/video/swell_$L.mp4 -frames:v 1 -vf "crop=1080:810:0:300,scale=800:600" -q:v 4 $OUT/video/t/swell_$L.jpg
  ls -la $OUT/video/swell_$L.mp4
done
