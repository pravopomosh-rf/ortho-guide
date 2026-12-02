#!/bin/bash
# Сохранить исходный код роликов из облачного компьютера в tts-data (не теряется при удалении чата).
# Запуск: bash savecode.sh <метка>   (например hum2). Архивирует /home/claude/{intro,st,amp3d,fib3d,hum3d,gang3d,kit*,night/lam/r/src}
# без node_modules/out/кадров, кладёт в code/patch/code_<метка>_<ддммЧЧММ>.tgz и пушит в tts-data.
set -e
TAG=${1:-auto}; TS=$(TZ=Asia/Jerusalem date +%d%m%H%M)
R=${TTSREPO:-/home/claude/ttsrepo}; cd /home/claude
DIRS=$(ls -d intro st amp3d fib3d hum3d gang3d wrist3d tib3d falls3d walker3d thr3d swell3d first3d achil3d enox3d arth3d ankle3d tibplat3d cell3d opday3d stage3d dfv3d ward3d waitk3d anest3d spine3d ksept3d shrepl3d poselab w kit* night/lam/r/src 2>/dev/null || true)
[ -z "$DIRS" ] && { echo "нечего сохранять"; exit 0; }
F=code/patch/code_${TAG}_${TS}.tgz
tar czf "$R/$F" --exclude=node_modules --exclude=out --exclude='*.mp4' --exclude='*.wav' --exclude='frames*' --exclude='fr_*' --exclude='sh_*.jpg' --exclude=kate.glb --exclude=poselab/shots --exclude=poselab/Michelle.glb --exclude=poselab/hum --exclude=poselab/wr --exclude='.cache' --exclude='w/zan' --exclude='w/aud' --exclude='w/aud2' --exclude='*.opus' --exclude='*.webm' --exclude='*.mp3' --warning=no-file-changed $DIRS || [ $? -eq 1 ]
SZ=$(stat -c%s "$R/$F"); echo "архив $F $((SZ/1024)) КБ"
[ $SZ -gt 45000000 ] && echo "ВНИМАНИЕ: >45 МБ — проверить, что попало в архив"
cd "$R" && git sparse-checkout add "/$F" 2>/dev/null; git add --sparse "$F" && git commit -qm "Код роликов: $TAG ($TS)" && { git push -q origin HEAD:tts-data || { git pull -q --rebase origin tts-data && git push -q origin HEAD:tts-data; }; } && echo "СОХРАНЕНО в tts-data: $F"
