IgKit (новый стиль роликов сайта, 29–30.11) — КОД НЕ СОХРАНЁН (проверено 01.12 03:15 автозапуском):
нет ни в tts-data, ни в main, ни на D:\Downloadsinsta_channel, ни в Загрузках, ни на Google Диске.
Пропали: intro/src/IgKit.tsx, Fib2.tsx, Tib2.tsx, AmpIG, WalkIG, FallsIG, ThrIG, SwellIG, rig.sh,
amp3d/film.html + walker.html (+render.py), fib3d/film2.html + shoulder.glb.
Сохранено: code/patch/code_fibtib_2911.tgz (fib3d/film.html — анатомия голени three.js, ankle_cut.glb не в архиве;
старые Fib.tsx/Tib.tsx Remotion), kit3d/ (three.js + Kate: лестница, палата — образец сцен с людьми).
Образец вида: ig_ref_tib_ru.jpg (кадр каждые 10 с из опубликованного video/tib_ru.mp4) —
Oswald-заголовок с акцентным словом (синий/зелёный/красный), моно-ярлык «> ТЕМА · 0N» сверху слева,
водяной знак @kokorin_georgii2005 сверху справа, цифра-призрак сцены контуром, светлый фон #eef1f6,
3D по центру, белая плашка субтитров снизу (слова подсвечиваются), чипы-факты с цветной левой чертой.
ПРАВИЛО: любой чат, собравший код ролика, сразу кладёт архив сюда: code/patch/code_<тема>_<ддмм>.tgz.

01.12 03:40 — IgKit v2 ВОССТАНОВЛЕН (оверлей): code/patch/code_igkit_0112.tgz (intro/src/IgKit.tsx + демо RootIg.tsx).
Проверка: igkit_v2_demo.png совпадает с образцом (ярлык, знак, цифра-призрак, Oswald-заголовок с акцентом, чипы, «Скорая 101», субтитры).
Установка: npm i remotion@4.0.250 @remotion/cli@4.0.250 react@18.3.1 react-dom@18.3.1 @fontsource/{oswald,jetbrains-mono,inter,heebo,cairo,noto-sans-hebrew,noto-sans-arabic};
cp node_modules/@fontsource/*/files/*-{500,600,700,800}-normal.woff2 public/fonts/. Шрифт тела 'IN'/'NSH'/'NSA' объявлять в композиции (как в Tib.tsx).
Ролик = старый Tib.tsx/Fib.tsx (code_fibtib_2911) + обёртка сцен IgScene/IgTitle/IgTopBar/IgGhost/IgSubs. 3D-клипы плеча — сделать заново (shoulder.glb потерян).
