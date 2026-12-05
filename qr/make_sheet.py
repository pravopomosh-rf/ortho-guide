# Laminated A4 welcome sheet with a big QR: python qr/make_sheet.py <page> <FONTS_DIR>
# Output: qr/sheets/<page>_<lang>.pdf (+ .png preview). Fonts: @fontsource (rubik, noto-sans-arabic).
import sys,os,io,base64,qrcode,qrcode.image.svg
from playwright.sync_api import sync_playwright
PAGE=sys.argv[1] if len(sys.argv)>1 else 'hip-path'; FONTS=sys.argv[2] if len(sys.argv)>2 else 'node_modules/@fontsource'
BASE='https://pravopomosh-rf.github.io/ortho-guide/ops/'
OUT=os.path.join(os.path.dirname(os.path.abspath(__file__)),'sheets')
TX={
'he':dict(dir='rtl',dep='אורתופדיה: מידע למטופלים',hi='ברוכים הבאים',sub='דפי מידע וסרטונים למטופלים ולמשפחות: הכנה, ניתוח והחלמה.',
 t='ניתוח במפרק הירך',t2='כל מה שצריך לדעת — לפי הסדר',scan='סרקו את הקוד במצלמת הטלפון',
 how=['פתחו את המצלמה בטלפון','כוונו אותה אל הקוד','לחצו על הקישור שמופיע'],help='קשה לסרוק? בקשו עזרה מבן משפחה או מהצוות.',
 inside='מה תמצאו באתר',steps=['הכנה לניתוח','יום הניתוח','אחרי הניתוח','בבית','שיקום'],
 feat=['סרטונים קצרים','טקסט גדול: כפתור ⁦A+⁩','עברית · العربية · Русский · English'],
 sos='קוצר נשימה פתאומי, כאב בחזה, אובדן הכרה: מד״א',disc='מידע כללי להסברה. הוא אינו מחליף את הנחיות הרופא והצוות המטפל.'),
'ar':dict(dir='rtl',dep='جراحة العظام: معلومات للمرضى',hi='أهلًا وسهلًا',sub='نشرات وفيديوهات للمرضى وذويهم: التحضير، العملية والتعافي.',
 t='عملية في مفصل الورك',t2='كل ما تحتاجون معرفته — بالترتيب',scan='امسحوا الرمز بكاميرا الهاتف',
 how=['افتحوا كاميرا الهاتف','وجّهوها نحو الرمز','اضغطوا على الرابط الذي يظهر'],help='صعب عليكم المسح؟ اطلبوا المساعدة من أحد الأقارب أو من الطاقم.',
 inside='ماذا ستجدون في الموقع',steps=['التحضير للعملية','يوم العملية','بعد العملية','في البيت','التأهيل'],
 feat=['فيديوهات قصيرة','نص كبير: زر ⁦A+⁩','العربية · עברית · Русский · English'],
 sos='ضيق نفس مفاجئ، ألم في الصدر، فقدان الوعي: نجمة داود الحمراء',disc='معلومات عامة للتثقيف. لا تُغني عن تعليمات الطبيب والطاقم المعالج.'),
'ru':dict(dir='ltr',dep='Ортопедия: памятки для пациентов',hi='Добро пожаловать',sub='Памятки и видео для пациентов и близких: подготовка, операция, восстановление.',
 t='Операция на тазобедренном суставе',t2='Всё, что нужно знать, — по порядку',scan='Наведите камеру телефона на код',
 how=['Откройте камеру телефона','Наведите её на код','Нажмите на появившуюся ссылку'],help='Трудно отсканировать? Попросите помочь родственника или персонал.',
 inside='Что вы найдёте на сайте',steps=['Подготовка к операции','День операции','После операции','Дома','Реабилитация'],
 feat=['Короткие видео','Крупный шрифт: кнопка ⁦A+⁩','Русский · עברית · العربية · English'],
 sos='Внезапная одышка, боль в груди, потеря сознания: скорая помощь',disc='Общая информация для пациентов. Не заменяет указаний врача и медицинской команды.'),
'en':dict(dir='ltr',dep='Orthopaedics: patient information',hi='Welcome',sub='Leaflets and videos for patients and families: preparation, surgery and recovery.',
 t='Hip surgery',t2='Everything you need to know — step by step',scan='Point your phone camera at the code',
 how=['Open your phone camera','Point it at the code','Tap the link that appears'],help='Hard to scan? Ask a family member or the staff to help.',
 inside='What you will find on the site',steps=['Preparing for surgery','Day of surgery','After surgery','At home','Rehabilitation'],
 feat=['Short videos','Large text: ⁦A+⁩ button','English · עברית · العربية · Русский'],
 sos='Sudden breathlessness, chest pain or loss of consciousness: call',disc='General information for patients. It does not replace your doctor\'s and care team\'s instructions.')}
def qr_svg(url):
  q=qrcode.QRCode(error_correction=qrcode.constants.ERROR_CORRECT_Q,border=2,box_size=10);q.add_data(url);q.make(fit=True)
  img=q.make_image(image_factory=qrcode.image.svg.SvgPathImage);b=io.BytesIO();img.save(b);return b.getvalue().decode()
PH={'hip-path':'media/img/p/thr-home.webp','knee-path':'media/img/sec_home.webp','spine-path':'media/img/sec_spine.webp','shoulder-path':'media/img/p/sec_arm.webp','wrist-path':'media/img/p/wrist-fracture.webp','ankle-path':'media/img/p/sec_leg.webp'}
def photo_b64():
  from PIL import Image
  f=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..',PH.get(PAGE,'media/img/sec_home.webp'))
  im=Image.open(f).convert('RGB');b=io.BytesIO();im.save(b,'JPEG',quality=86);return base64.b64encode(b.getvalue()).decode()
PHOTO=photo_b64()
CAP={'he':'התמונה להמחשה בלבד','ar':'الصورة للتوضيح فقط','ru':'Фото — иллюстрация','en':'Illustrative photo'}
def ff(fam,file,w): return "@font-face{font-family:%s;font-weight:%d;src:url(data:font/woff2;base64,%s)}"%(fam,w,base64.b64encode(open(os.path.join(FONTS,file),'rb').read()).decode())
CSS=''.join([ff('R','rubik/files/rubik-%s-%d-normal.woff2'%(s,w),w) for s in ['hebrew','latin','cyrillic'] for w in (400,500,700)]+[ff('A','noto-sans-arabic/files/noto-sans-arabic-arabic-%d-normal.woff2'%w,w) for w in (400,700)])
STY='''@page{size:A4;margin:0}*{box-sizing:border-box;margin:0;padding:0}html{overflow:hidden;width:210mm;height:297mm}
body{width:210mm;height:297mm;font-family:R,A,sans-serif;color:#1d2b2a;background:#fbf7f0;position:relative;overflow:hidden;display:flex;flex-direction:column}
body.ar{font-family:A,R,sans-serif}
.top{height:98mm;background-size:cover;background-position:center 30%;color:#fff;padding:0 16mm 9mm;position:relative;overflow:hidden;display:flex;flex-direction:column;justify-content:flex-end}.top>*{position:relative;z-index:1}.top:before{content:'';position:absolute;inset:0;background:linear-gradient(to top,rgba(14,61,56,.97) 0%,rgba(20,86,79,.82) 38%,rgba(20,86,79,.15) 70%,rgba(20,86,79,0) 100%)}.cap{position:absolute;top:4mm;inset-inline-end:5mm;font-size:8pt;color:#fff;background:rgba(0,0,0,.35);padding:1mm 2.5mm;border-radius:2mm;z-index:1}.brand{position:absolute;top:6mm;inset-inline-start:16mm;background:rgba(255,255,255,.92);color:#14564f;font-weight:700;font-size:12pt;padding:2mm 4.5mm;border-radius:10mm;z-index:1}

.dep{font-size:15pt;opacity:.9;font-weight:500;letter-spacing:.3px}
.hi{font-size:20pt;font-weight:500;line-height:1.2;margin-top:2mm;opacity:.95}.tt{font-size:34pt;font-weight:700;line-height:1.12;margin-top:1mm}
.sub{font-size:14.5pt;line-height:1.4;margin-top:2mm;max-width:170mm;opacity:.95}
.mid{padding:7mm 16mm 0;display:flex;gap:10mm;align-items:flex-start}
.qrbox{flex:0 0 66mm;background:#fff;border-radius:6mm;padding:5mm;box-shadow:0 2mm 6mm rgba(0,0,0,.08);border:1.2mm solid #f0a24f;text-align:center}
.qrbox svg{width:100%;height:auto;display:block}
.scan{font-size:14pt;font-weight:700;color:#14564f;margin-top:2mm;line-height:1.3}
.info{flex:1}
.t{font-size:23pt;font-weight:700;line-height:1.15;color:#14564f}
.t2{font-size:15pt;color:#46595a;margin-top:2mm;line-height:1.35}
ol.how{list-style:none;margin-top:4mm}
ol.how li{display:flex;align-items:center;gap:4mm;font-size:15.5pt;line-height:1.3;margin:2.8mm 0}
ol.how b{flex:0 0 11mm;height:11mm;border-radius:50%;background:#1f7a70;color:#fff;display:flex;align-items:center;justify-content:center;font-size:17pt}
.help{font-size:14pt;color:#46595a;margin-top:4mm;line-height:1.4;background:#fff3e3;border-radius:3mm;padding:3mm 4mm}
.ins{margin:6mm 16mm 0}
.ins h2{font-size:19pt;color:#14564f;margin-bottom:4mm}
.steps{display:flex;gap:3mm}
.steps div{flex:1;background:#fff;border-radius:4mm;padding:3mm 2mm;text-align:center;font-size:13pt;font-weight:500;line-height:1.25;border-top:2mm solid #1f7a70;min-height:18mm}
.steps i{display:block;font-style:normal;font-weight:700;font-size:24pt;color:#14564f;margin-bottom:1mm}
.feat{display:flex;gap:3mm;margin-top:4mm;flex-wrap:wrap}
.feat span{background:#e3f2ee;border-radius:10mm;padding:2mm 4.5mm;font-size:12.5pt;color:#14564f;font-weight:500}
.sos{margin:auto 16mm 0;background:#fdecea;border:1mm solid #b3261e;border-radius:5mm;padding:4mm 6mm;display:flex;align-items:center;gap:5mm}
.sos .n{font-size:34pt;font-weight:700;color:#b3261e;line-height:1}
.sos .x{font-size:15pt;font-weight:500;line-height:1.35}
.foot{margin:4mm 16mm 9mm;font-size:11pt;color:#46595a;line-height:1.45;text-align:center}
body>*{flex-shrink:0}body.ru .t{font-size:21pt}body.ru .qrbox{flex-basis:64mm}body.ru .steps div{min-height:18mm}body.ru ol.how li{margin:2.5mm 0}body.ru .feat{margin-top:4mm}body.ru .tt{font-size:25pt}body.ru .top{height:86mm}body.ru .t2{font-size:14pt!important}body.en .tt{font-size:28pt}body.en .sub{font-size:13.5pt}body.en .help{font-size:13pt}body.ru .sub{font-size:13.5pt}body.ru .help{font-size:13pt}body.ru .mid,body.en .mid{padding-top:7mm}body.ru .ins,body.en .ins{margin-top:7mm}
.foot u{text-decoration:none;direction:ltr;unicode-bidi:isolate;font-weight:500}
'''
import re
SRC=open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','ops',PAGE+'.html'),encoding='utf8').read()
def html(L):
  t=dict(TX[L]);url=BASE+PAGE+'.html#lang='+L
  m=re.search(r'<div data-l="%s"><a class="back"[^>]*>[^<]*</a><div class="d">[^<]*</div><h1>([^<]*)</h1>'%L,SRC)
  if m: t['t']=m.group(1).split(':')[0].strip()
  return f'''<!doctype html><html lang="{L}" dir="{t['dir']}"><head><meta charset="utf-8"><title>{t['t']} — QR</title><style>{CSS}{STY}</style></head><body class="{L}">
<div class="top" style="background-image:url(data:image/jpeg;base64,{PHOTO})"><div class="brand">{t['dep']}</div><div class="cap">{CAP[L]}</div><div class="hi">{t['hi']}</div><div class="tt">{t['t']}</div><div class="sub">{t['sub']}</div></div>
<div class="mid"><div class="qrbox">{qr_svg(url)}<div class="scan">{t['scan']}</div></div>
<div class="info"><div class="t2" style="font-weight:700;color:#14564f;font-size:18pt">{t['t2']}</div>
<ol class="how">{''.join(f'<li><b>{i+1}</b>{s}</li>' for i,s in enumerate(t['how']))}</ol><div class="help">{t['help']}</div></div></div>
<div class="ins"><h2>{t['inside']}</h2><div class="steps">{''.join(f'<div><i>{i+1}</i>{s}</div>' for i,s in enumerate(t['steps']))}</div>
<div class="feat">{''.join(f'<span>{s}</span>' for s in t['feat'])}</div></div>
<div class="sos"><div class="n">101</div><div class="x">{t['sos']} <b>101</b></div></div>
<div class="foot">{t['disc']}<br><u>{url.replace('https://','')}</u></div></body></html>'''
os.makedirs(OUT,exist_ok=True)
with sync_playwright() as p:
  b=p.chromium.launch(executable_path=os.environ['ProgramFiles']+r'\Google\Chrome\Application\chrome.exe')
  pg=b.new_page(viewport={'width':794,'height':1123})
  for L in (sys.argv[3].split(',') if len(sys.argv)>3 else ['he','ru','ar','en']):
    pg.set_content(html(L),wait_until='load');pg.evaluate('document.fonts.ready')
    pg.pdf(path=f'{OUT}/{PAGE}_{L}.pdf',width='210mm',height='297mm',print_background=True)
    pg.screenshot(path=f'{OUT}/{PAGE}_{L}.png');print('ok',L)
  b.close()
