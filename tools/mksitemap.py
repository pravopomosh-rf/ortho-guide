#!/usr/bin/env python3
"""mksitemap.py — карта сайта и видеометки из одного источника (28.11).

Запуск из корня репо:  python3 tools/mksitemap.py
1) tools/vmeta.py → media/vmeta.json (какие ролики реально есть на страницах, по языкам, длительность);
2) главная index.html: класс карточки «vd» и метка «▶ Видео · м:сс» — по vmeta (карточка без ролика → без метки);
3) ops/sitemap.html (ru/he/ar/en): разделы и порядок — как на главной (маршрут «всё по порядку» первым,
   подразделы h3 как на главной), у каждой страницы — языки, на которых есть ролик. Блок am не трогается.
После запуска: python3 tools/mknav.py (поиск) и python3 tools/launch.py.
"""
import re, os, json, html, subprocess, sys
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
os.chdir(R)
subprocess.run([sys.executable, 'tools/vmeta.py'], check=True, stdout=subprocess.DEVNULL)
VM = json.load(open('media/vmeta.json', encoding='utf8'))
LS = ['ru', 'he', 'ar', 'en']
T = lambda x: re.sub(r'\s+', ' ', html.unescape(re.sub(r'<[^>]+>', ' ', x))).strip()
E = lambda x: html.escape(x, quote=False)
VW = {'ru': '▶ Видео', 'he': '▶ סרטון', 'ar': '▶ فيديو', 'en': '▶ Video'}
LN = {'ru': {'ru': 'русский', 'he': 'иврит', 'ar': 'арабский', 'en': 'английский'},
      'he': {'ru': 'רוסית', 'he': 'עברית', 'ar': 'ערבית', 'en': 'אנגלית'},
      'ar': {'ru': 'الروسية', 'he': 'العبرية', 'ar': 'العربية', 'en': 'الإنجليزية'},
      'en': {'ru': 'Russian', 'he': 'Hebrew', 'ar': 'Arabic', 'en': 'English'}}
NONE = {'ru': 'видео пока нет', 'he': 'עדיין אין סרטון', 'ar': 'لا يوجد فيديو بعد', 'en': 'no video yet'}
RES = {'ru': 'Исследования: что нового в мире', 'he': 'מחקרים: מה חדש בעולם', 'ar': 'أبحاث: ما الجديد في العالم', 'en': 'Research: what is new worldwide'}
EXTRA = {'wrist-path.html': 'arm'}   # маршрут, которого нет на главной
LONG = 'spinelong'                    # карточка «Длинная фиксация» (to=long) — свой ролик

def vinfo(href, L):
    page = href.split('/')[-1].split('#')[0]
    m = VM.get(page, {})
    if 'to=long' in href:
        out = {}
        for l, x in m.items():
            for v in x['all']:
                if os.path.basename(v['f']).startswith(LONG + '_'): out[l] = v
        return out
    return {l: x['main'] for l, x in m.items()}

# ---------- 2) главная ----------
idx = open('index.html', encoding='utf8').read()
cnt = [0, 0]
def fixcard(m):
    cls, href, L, body = m.group(1), m.group(2), m.group(3), m.group(4)
    if L not in LS: return m.group(0)
    vi = vinfo(href, L).get(L)
    body = re.sub(r'<span class="chip v">[^<]*</span>', '', body)
    if vi:
        cnt[0] += 1
        return '<a class="pc vd" href="%s">%s<span class="chip v">%s · %s</span></a>' % (href, body, VW[L], vi['d'])
    cnt[1] += 1
    return '<a class="pc" href="%s">%s</a>' % (href, body)
idx = re.sub(r'<a class="(pc(?: vd)?)" href="(ops/[a-z0-9-]+\.html#lang=(\w\w)[^"]*)">((?:(?!</a>).)*)</a>', fixcard, idx, flags=re.S)
open('index.html', 'w', encoding='utf8').write(idx)
print('главная: с видео', cnt[0], 'без видео', cnt[1])

# ---------- 3) карта сайта ----------
def block_h(s, L):
    i = s.find('<header>'); j = s.find('</header>'); s = s[i:j]
    m = re.search(r'<div data-l="%s">(.*?)</div><div data-l=' % L, s, re.S)
    return m.group(1) if m else ''
def h1(page, L):
    p = 'ops/' + page
    if not os.path.exists(p): return None
    m = re.search(r'<h1>(.*?)</h1>', block_h(open(p, encoding='utf8').read(), L), re.S)
    return T(m.group(1)) if m else None

def li(href, title, L):
    rel = href[4:] if href.startswith('ops/') else href
    rel = rel.replace('&amp;', '&').replace('&', '&amp;')
    vi = vinfo(href, L)
    base = rel.split('#')[0]
    if vi:
        langs = ' '.join('<a class="vlang" href="%s#lang=%s%s">%s</a>' % (base, l, '&amp;to=long' if 'to=long' in href else '', LN[L][l]) for l in LS if l in vi)
        tag = ' <span class="vchip">%s · %s: %s</span>' % (VW[L], vi[L]['d'] if L in vi else next(iter(vi.values()))['d'], langs)
    else:
        tag = ' <span class="mnone">%s</span>' % NONE[L]
    return '<li><a href="%s">%s</a>%s</li>' % (rel, E(title), tag)

sm = open('ops/sitemap.html', encoding='utf8').read()
for L in LS:
    ib = idx[idx.find('<div data-l="%s"><a class="warnbar' % L):]
    ib = ib[:ib.find('<div data-l=', 10)]
    out = []
    for m in re.finditer(r'<section class="reg" id="r_(\w+)_%s"><h2 class="regh">(?:<img[^>]*>)?(.*?)</h2>(.*?)</section>' % L, ib, re.S):
        key, title, body = m.group(1), T(m.group(2)), m.group(3)
        rows = []; seen = set()
        pb = re.search(r'<a class="pathbar" href="([^"#]*)#lang=%s"[^>]*>.*?<b>(.*?)</b>' % L, body, re.S)
        if pb: rows.append(li(pb.group(1) + '#lang=' + L, T(pb.group(2)), L)); seen.add(pb.group(1))
        for pn, sk in EXTRA.items():
            if sk == key and h1(pn, L): rows.append(li('ops/' + pn + '#lang=' + L, h1(pn, L), L)); seen.add('ops/' + pn)
        parts = re.split(r'<h3 class="subh">(.*?)</h3>', body)
        html_rows = ''
        for k, part in enumerate(parts):
            if k % 2 == 1:
                html_rows += '</ul><h3>%s</h3><ul class="maplist">' % E(T(part)); continue
            for c in re.finditer(r'<a class="pc[^"]*" href="([^"]+)">.*?<span class="pt">(.*?)</span>', part, re.S):
                href = c.group(1).replace('&amp;', '&'); key2 = href.split('#lang=')[0] + ('#long' if 'to=long' in href else '')
                if key2 in seen: continue
                seen.add(key2)
                html_rows += li(href.replace('#lang=%s' % L, '#lang=%s' % L), T(c.group(2)), L)
        out.append('<section class="map"><h2>%s</h2><ul class="maplist">%s%s</ul></section>' % (E(title), ''.join(rows), html_rows))
    out.append('<section class="map"><ul class="maplist"><li><a href="research.html#lang=%s">%s</a></li></ul></section>' % (L, E(RES[L])))
    # вставка: между вводным абзацем s0 и разделом «как пользоваться» (последняя section)
    a = sm.find('<div data-l="%s"><section id="s0_%s">' % (L, L))
    s0e = sm.find('</section>', a) + len('</section>')
    endblk = sm.find('<div data-l=', s0e)
    if endblk < 0: endblk = sm.find('</main>', s0e)
    blk = sm[s0e:endblk]
    last = blk.rfind('<section class="map"><h2>')
    sm = sm[:s0e] + ''.join(out) + blk[last:] + sm[endblk:]
open('ops/sitemap.html', 'w', encoding='utf8').write(sm)
print('карта сайта: обновлены', ', '.join(LS))
