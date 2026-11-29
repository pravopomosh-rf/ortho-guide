Набор 3D-роликов второго чата (29.11): three.js + Kate (kate.glb с D:\Downloadsinsta_channel\01_ПРОЕКТЫ\patient_edu\06_laminectomy), без Remotion.
Восстановить: mkdir web; cd web; npm i three@0.160.0 @fontsource/oswald @fontsource/heebo @fontsource/cairo @fontsource/jetbrains-mono @fontsource/inter; положить kate.glb; first.json/ward.json — из корня tts-data; озвучка aud/first, aud/ward.
index.html — лестница (кадры по kin.js, озвучка берётся из старого video/stairs_L.mp4); ward.html — «Первые часы»; ward2.html — «В палате».
Рендер: node render.js L out.mp4 | FPS=15 PAGE=ward2.html QD='[длительности]' node renderp.js L out.mp4; целиком — bash wardjob.sh L / ward2job.sh L (пути /home/claude/st, /home/claude/fw*/aud).
