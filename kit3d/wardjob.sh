#!/bin/bash
# bash wardjob.sh LANG -> out/first_LANG.mp4
L=$1;A=/home/claude/fw/aud/$L;cd /home/claude/st
D=$(python3 -c "
import subprocess
print('['+','.join('%.3f'%float(subprocess.check_output(['ffprobe','-v','error','-show_entries','format=duration','-of','csv=p=0','$A/F0%d.opus'%i]).decode()) for i in range(1,10))+']')")
echo "$L $D"
FPS=15 PAGE=ward.html QD="$D" node renderp.js $L out/first_${L}_silent.mp4 > out/w_$L.log 2>&1
python3 - "$D" "$A" "$L" <<'PY'
import json,sys,subprocess
d=json.loads(sys.argv[1]);A=sys.argv[2];L=sys.argv[3];t=0.4;ins=[];fl=[]
for i,x in enumerate(d):
  ins+=['-i',f'{A}/F0{i+1}.opus'];ms=int(t*1000);fl.append(f'[{i+1}:a]aresample=48000,adelay={ms}|{ms}[a{i}]');t+=x+0.7
mix=''.join(f'[a{i}]' for i in range(9))+'amix=inputs=9:normalize=0[out]'
subprocess.run(['ffmpeg','-v','error','-y','-i',f'out/first_{L}_silent.mp4']+ins+['-filter_complex',';'.join(fl)+';'+mix,'-map','0:v','-map','[out]','-c:v','copy','-c:a','aac','-b:a','128k','-ac','1','-movflags','+faststart',f'out/first_{L}.mp4'],check=True)
PY
ls -la out/first_$L.mp4
