# A4 QR sheet, layouts from the design review of 06.12.2026:
#   python qr/make_sheet2.py <page> <FONTS_DIR> <langs> <A|B> [outdir]
# A = stand: QR in the centre, no photo.  B = handout: small photo at the side.
import sys, os, io, re, base64, qrcode, qrcode.image.svg
from playwright.sync_api import sync_playwright
PAGE, FONTS, LANGS, LAY = sys.argv[1], sys.argv[2], sys.argv[3].split(','), sys.argv[4]
HERE = os.path.dirname(os.path.abspath(__file__))
OUT = sys.argv[5] if len(sys.argv) > 5 else os.path.join(HERE, 'sheets')
BASE = 'https://pravopomosh-rf.github.io/ortho-guide/ops/'
TX = {
 'ru': dict(dir='ltr', hi='Добро пожаловать', subA='Памятки и видео по шагам.', subB='Памятки и видео по шагам — для пациентов и близких',
   cta='Откройте памятку по <span class="nw">QR-коду</span>', how=['Откройте камеру', 'Наведите её на код', 'Нажмите на появившуюся ссылку'],
   help='Не получается открыть? Попросите сотрудника отделения помочь.', orl='Адрес:',
   inside='Что внутри', steps=['Подготовка', 'Ваша операция', 'Первые дни', 'Выписка и дома', 'Реабилитация'],
   sos='Звоните сразу, если внезапно появились одышка, боль в груди или потеря сознания.', disc='Общая информация. Следуйте указаниям вашей лечащей команды.',
   cap='Фото — иллюстрация'),
 'he': dict(dir='rtl', hi='ברוכים הבאים', subA='דפי מידע וסרטונים, שלב אחר שלב.', subB='דפי מידע וסרטונים, שלב אחר שלב — למטופלים ולבני המשפחה',
   cta='סרקו את <span class="nw">קוד ה־<bdi dir="ltr">QR</bdi></span>', how=['פתחו את המצלמה', 'כוונו אותה אל הקוד', 'לחצו על הקישור שיופיע'],
   help='לא מצליחים לפתוח? בקשו עזרה מצוות המחלקה.', orl='כתובת:',
   inside='מה בפנים', steps=['הכנה לניתוח', 'הניתוח שלכם', 'הימים הראשונים', 'שחרור והמשך בבית', 'שיקום'],
   sos='חייגו מיד אם יש קוצר נשימה פתאומי, כאב בחזה או אובדן הכרה.', disc='זהו מידע כללי. פעלו לפי הנחיות הצוות המטפל שלכם.',
   cap='התמונה להמחשה בלבד'),
 'ar': dict(dir='rtl', hi='أهلًا وسهلًا', subA='نشرات وفيديوهات خطوة بخطوة.', subB='نشرات وفيديوهات خطوة بخطوة — للمرضى وذويهم',
   cta='امسحوا <span class="nw">رمز <bdi dir="ltr">QR</bdi></span>', how=['افتحوا كاميرا الهاتف', 'وجّهوها نحو الرمز', 'اضغطوا على الرابط الذي يظهر'],
   help='إذا لم تتمكّنوا من فتح الرابط، فاطلبوا المساعدة من طاقم القسم.', orl='العنوان:',
   inside='ماذا في الداخل', steps=['التحضير للعملية', 'عمليتكم', 'الأيام الأولى', 'الخروج والتعافي في البيت', 'إعادة التأهيل'],
   sos='اتصلوا فورًا عند ضيق نفس مفاجئ أو ألم في الصدر أو فقدان الوعي.', disc='هذه معلومات عامة. اتّبعوا تعليمات فريقكم المعالج.',
   cap='الصورة للتوضيح فقط'),
 'en': dict(dir='ltr', hi='Welcome', subA='Step-by-step leaflets and videos.', subB='Step-by-step leaflets and videos — for patients and families',
   cta='Open the leaflet with the QR code', how=['Open your camera', 'Point it at the code', 'Tap the link that appears'],
   help='Cannot open it? Ask a member of the ward staff to help.', orl='Address:',
   inside='What is inside', steps=['Preparation', 'Your surgery', 'The first days', 'Discharge and home', 'Rehabilitation'],
   sos='Call at once for sudden breathlessness, chest pain or loss of consciousness.', disc='General information. Follow your care team\'s instructions.',
   cap='Illustrative photo'),
}
PH = {'hip-path': ('media/img/sec_home.webp', '62% 20%'), 'knee-path': ('media/img/sec_home.webp', '70% 20%'),
      'spine-path': ('media/img/sec_spine.webp', '75% 15%'), 'shoulder-path': ('media/img/p/sec_arm.webp', '62% 20%'),
      'wrist-path': ('media/img/p/wrist-fracture.webp', '35% 20%'), 'ankle-path': ('media/img/p/sec_leg.webp', '45% 15%')}

def qr_svg(url):
    q = qrcode.QRCode(error_correction=qrcode.constants.ERROR_CORRECT_Q, border=4, box_size=10)
    q.add_data(url); q.make(fit=True)
    b = io.BytesIO(); q.make_image(image_factory=qrcode.image.svg.SvgPathImage).save(b); return b.getvalue().decode()

def photo():
    from PIL import Image
    f, pos = PH.get(PAGE, ('media/img/sec_home.webp', 'center'))
    im = Image.open(os.path.join(HERE, '..', f)).convert('RGB'); b = io.BytesIO(); im.save(b, 'JPEG', quality=88)
    return base64.b64encode(b.getvalue()).decode(), pos

def ff(fam, file, w):
    return "@font-face{font-family:%s;font-weight:%d;src:url(data:font/woff2;base64,%s)}" % (
        fam, w, base64.b64encode(open(os.path.join(FONTS, file), 'rb').read()).decode())
CSS = ''.join([ff('R', 'rubik/files/rubik-%s-%d-normal.woff2' % (s, w), w) for s in ['hebrew', 'latin', 'cyrillic'] for w in (400, 600, 700)] +
              [ff('A', 'noto-sans-arabic/files/noto-sans-arabic-arabic-%d-normal.woff2' % w, w) for w in (400, 600, 700)])

COMMON = '''@page{size:A4;margin:0}*{box-sizing:border-box;margin:0;padding:0}html{width:210mm;height:297mm;overflow:hidden}
body{width:210mm;height:297mm;font-family:R,A,sans-serif;position:relative;overflow:hidden;display:flex;flex-direction:column}
body.ar{font-family:A,R,sans-serif}body>*{flex-shrink:0}
.ltr{direction:ltr;unicode-bidi:isolate}.nw{white-space:nowrap}bdi{unicode-bidi:isolate}
.qr{background:#fff;border-radius:3mm}.qr svg{display:block;width:100%;height:auto}
.url{font-size:13pt;font-weight:600;word-break:break-all;line-height:1.3}
.sos{display:flex;align-items:center;gap:5mm;background:#FBECE9;border-radius:4mm;border-inline-start:2.2mm solid #A32222}
.sos .n{font-weight:700;color:#A32222;line-height:1}
.sos .x{font-size:15pt;line-height:1.35;color:#3a1a1a}
.disc{font-size:11.5pt;line-height:1.3}
.stp{list-style:none;display:flex;flex-wrap:wrap;gap:2mm 6mm}
.stp li{font-size:15.5pt;line-height:1.3;display:flex;align-items:center}
.stp li i{font-style:normal;font-weight:700;font-size:.8em;flex:0 0 6.5mm;height:6.5mm;border-radius:50%;background:#e2ece8;color:#145B52;display:inline-flex;align-items:center;justify-content:center;margin-inline-end:2mm}
'''
A = '''body{background:#F7FAF8;color:#172724;padding:15mm 16mm 12mm}
.hd{border-bottom:.5mm solid #D6E3DD;padding-bottom:6mm}
.hi{font-size:19pt;color:#145B52;font-weight:600}.tt{font-size:36pt;font-weight:700;line-height:1.12;margin-top:2mm}.sb{font-size:17pt;margin-top:3mm;color:#3d4f4b}
.cta{font-size:22pt;font-weight:700;text-align:center;color:#145B52;margin-top:9mm}
.qr{width:84mm;margin:5mm auto 0;box-shadow:0 0 0 .4mm #D6E3DD}
.how{list-style:none;display:flex;justify-content:center;gap:7mm;margin-top:7mm}
.how li{font-size:16.5pt;line-height:1.25;display:flex;align-items:center;gap:3mm;max-width:58mm}
.how b{flex:0 0 10mm;height:10mm;border-radius:50%;border:.6mm solid #145B52;color:#145B52;display:flex;align-items:center;justify-content:center;font-size:13pt}
.help{font-size:15pt;text-align:center;margin-top:6mm;color:#3d4f4b}
.adr{text-align:center;margin-top:2mm;color:#145B52}
.ins{margin-top:auto;border-top:.5mm solid #D6E3DD;padding-top:5mm}.ins h2{font-size:15pt;color:#145B52;margin-bottom:2mm;font-weight:600}
.stp{color:#172724}
.sos{margin-top:6mm;padding:5mm 6mm}.sos .n{font-size:30pt}
.disc{margin-top:4mm;color:#52625f;text-align:center}
body.ru .tt{font-size:29pt}body.ar .tt{font-size:32pt}body.ru .qr,body.ar .qr{width:76mm}body.ru .cta,body.ar .cta{margin-top:6mm}body.ru .how,body.ar .how{margin-top:5mm}body.ar .sb,body.ar .help{font-size:14.5pt}body.ar .ins{padding-top:3mm}body.ar .sos{margin-top:4mm}body.ar .how li,body.he .how li{max-width:60mm}
'''
B = '''body{background:#FCF7EF;color:#262B27;padding:14mm 14mm 12mm}
.hd{display:flex;gap:8mm;align-items:stretch}
.hdt{flex:1;display:flex;flex-direction:column;justify-content:center}
.hi{font-size:18pt;color:#14594F;font-weight:600}.tt{font-size:31pt;font-weight:700;line-height:1.13;margin-top:2mm}.sb{font-size:15.5pt;margin-top:3mm;color:#4a4f4a;line-height:1.35}
.ph{flex:0 0 74mm;height:84mm;border-radius:5mm;background-size:cover;position:relative;overflow:hidden}
.ph span{position:absolute;bottom:2mm;inset-inline-start:2mm;font-size:8.5pt;background:rgba(255,255,255,.85);color:#333;padding:.6mm 2mm;border-radius:2mm}
.mid{display:flex;gap:9mm;margin-top:11mm;align-items:center;background:#fff;border-radius:5mm;padding:6mm;box-shadow:0 .6mm 2mm rgba(0,0,0,.05)}
.mid .qr{flex:0 0 74mm}
.mid .r{flex:1}
.cta{font-size:21pt;font-weight:700;color:#14594F;line-height:1.25}
.how{list-style:none;margin-top:4mm}
.how li{font-size:17pt;line-height:1.3;display:flex;align-items:center;gap:3mm;margin-top:4mm}
.how b{flex:0 0 10mm;height:10mm;border-radius:50%;background:#14594F;color:#fff;display:flex;align-items:center;justify-content:center;font-size:13pt}
.help{font-size:15pt;margin-top:7mm;color:#4a4f4a}
.adr{margin-top:1.5mm;color:#14594F}
.ins{margin-top:9mm}.ins h2{font-size:18pt;color:#14594F;margin-bottom:2mm}
.sos{margin-top:auto;padding:5mm 6mm}.sos .n{font-size:30pt}
.disc{margin-top:4mm;color:#5d625d}
body.ru .tt{font-size:26pt}body.ar .ph{height:78mm}body.ar .tt{font-size:28pt}body.ar .mid{margin-top:8mm}body.ar .ins{margin-top:6mm}.stp li{font-size:16pt}
'''

SRC = open(os.path.join(HERE, '..', 'ops', PAGE + '.html'), encoding='utf8').read()

def html(L):
    t = dict(TX[L]); url = BASE + PAGE + '.html#lang=' + L
    m = re.search(r'<div data-l="%s"><a class="back"[^>]*>[^<]*</a><div class="d">[^<]*</div><h1>([^<]*)</h1>' % L, SRC)
    title = m.group(1).split(':')[0].strip() if m else PAGE
    how = ''.join(f'<li><b>{i+1}</b><span>{s}</span></li>' for i, s in enumerate(t['how']))
    steps = t['steps']
    if not PAGE.endswith('-path'):
        mi = SRC.find('<main>'); mb = re.search(r'<div data-l="%s">(.*?)(?=<div data-l="(?:ru|he|ar|en|am)">|</main>)' % L, SRC[mi:], re.S)
        hs = [re.sub(r'<[^>]+>', '', h).strip() for h in re.findall(r'<h2[^>]*>(.*?)</h2>', mb.group(1) if mb else '', re.S)]
        hs = hs[2:] if len(hs) > 6 else hs
        out = []
        for h in hs:
            h = h if len(h) <= 38 else h[:36].rsplit(' ', 1)[0] + '…'
            if h not in out: out.append(h)
        if len(out) >= 3: steps = out[:5]
    stp = ''.join(f'<li><i>{i+1}</i>{s}</li>' for i, s in enumerate(steps))
    sos = f'<div class="sos"><div class="n"><bdi dir="ltr">101</bdi></div><div class="x">{t["sos"]}</div></div>'
    adr = f'<div class="adr url"><span class="ltr">{url.replace("https://", "")}</span></div>'
    if LAY == 'A':
        body = (f'<div class="hd"><div class="hi">{t["hi"]}</div><div class="tt">{title}</div><div class="sb">{t["subA"]}</div></div>'
                f'<div class="cta">{t["cta"]}</div><div class="qr">{qr_svg(url)}</div><ol class="how">{how}</ol>'
                f'<div class="help">{t["help"]}</div>{adr}'
                f'<div class="ins"><h2>{t["inside"]}</h2><ul class="stp">{stp}</ul></div>{sos}<div class="disc">{t["disc"]}</div>')
        sty = A
    else:
        img, pos = photo()
        body = (f'<div class="hd"><div class="hdt"><div class="hi">{t["hi"]}</div><div class="tt">{title}</div><div class="sb">{t["subB"]}</div></div>'
                f'<div class="ph" style="background-image:url(data:image/jpeg;base64,{img});background-position:{pos}"><span>{t["cap"]}</span></div></div>'
                f'<div class="mid"><div class="qr">{qr_svg(url)}</div><div class="r"><div class="cta">{t["cta"]}</div><ol class="how">{how}</ol></div></div>'
                f'<div class="help">{t["help"]}</div>{adr}'
                f'<div class="ins"><h2>{t["inside"]}</h2><ul class="stp">{stp}</ul></div>{sos}<div class="disc">{t["disc"]}</div>')
        sty = B
    return (f'<!doctype html><html lang="{L}" dir="{t["dir"]}"><head><meta charset="utf-8"><title>{title} — QR</title>'
            f'<style>{CSS}{COMMON}{sty}</style></head><body class="{L}">{body}</body></html>')

os.makedirs(OUT, exist_ok=True)
with sync_playwright() as p:
    b = p.chromium.launch(executable_path=os.environ['ProgramFiles'] + r'\Google\Chrome\Application\chrome.exe')
    pg = b.new_page(viewport={'width': 794, 'height': 1123})
    for L in LANGS:
        pg.set_content(html(L), wait_until='load'); pg.evaluate('document.fonts.ready')
        over = pg.evaluate('document.body.scrollHeight>document.body.clientHeight+2')
        for lvl in (1, 2, 3):
            if not pg.evaluate('document.body.scrollHeight>document.body.clientHeight+1'): break
            pg.evaluate("""l=>{const b=document.body,q=document.querySelector('.qr'),tt=document.querySelector('.tt');
              const fs=parseFloat(getComputedStyle(tt).fontSize);tt.style.fontSize=(fs*0.86)+'px';
              q.style.width=(q.getBoundingClientRect().width*0.9)+'px';
              const li=[...document.querySelectorAll('.stp li')];li.slice(l==1?4:3).forEach(x=>x.remove());
              if(l==3){document.querySelectorAll('.cta,.how,.help').forEach(x=>{x.style.marginTop='2mm'})}}""", lvl)
        pg.pdf(path=f'{OUT}/{PAGE}_{L}_{LAY}.pdf', width='210mm', height='297mm', print_background=True)
        pg.screenshot(path=f'{OUT}/{PAGE}_{L}_{LAY}.png'); print('ok', L, LAY, pg.evaluate('document.body.scrollHeight-document.body.clientHeight'))
    b.close()
