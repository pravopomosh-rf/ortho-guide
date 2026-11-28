#!/usr/bin/env python3
# vmeta.py — единый источник метаданных видео: для каждой страницы ops/*.html и языка —
# список роликов (файл, длительность). Пишет media/vmeta.json. Запуск из корня: python3 tools/vmeta.py
import re, glob, os, json, subprocess
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
LS = ['ru', 'he', 'ar', 'en']
def block(s, L):
    out = []
    for m in re.finditer(r'<div data-l="%s">' % L, s):
        i = m.end(); depth = 1; j = i
        for t in re.finditer(r'<(/?)div\b[^>]*>', s[i:]):
            depth += -1 if t.group(1) else 1
            if depth == 0: j = i + t.start(); break
        out.append(s[i:j])
    return ' '.join(out)
_d = {}
def dur(f):
    if f not in _d:
        try: _d[f] = float(subprocess.check_output(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', f]))
        except Exception: _d[f] = 0
    return _d[f]
def mmss(x): x = int(round(x)); return '%d:%02d' % (x // 60, x % 60)
M = {}
for f in sorted(glob.glob(R + '/ops/*.html')):
    name = os.path.basename(f); s = open(f, encoding='utf8').read()
    i = s.find('<main'); s = s[i:] if i >= 0 else s
    for L in LS:
        b = block(s, L); vids = []
        for v in re.finditer(r'<video\b[^>]*\bsrc="\.\./(video/[^"?]+\.mp4)', b):
            p = R + '/' + v.group(1)
            if os.path.exists(p) and dur(p) > 5: vids.append({'f': v.group(1), 'd': mmss(dur(p)), 's': round(dur(p))})
        if vids: M.setdefault(name, {})[L] = vids
from collections import Counter
use = Counter(v['f'].rsplit('_', 1)[0] for n in M for L in M[n] for v in M[n][L] if L == 'ru')
for n in M:
    for L in M[n]:
        own = [v for v in M[n][L] if use[v['f'].rsplit('_', 1)[0]] <= 1] or M[n][L]
        M[n][L] = {'main': own[0], 'all': M[n][L]}
json.dump(M, open(R + '/media/vmeta.json', 'w'), ensure_ascii=False, indent=0, sort_keys=True)
if __name__ == '__main__':
    for n in sorted(glob.glob(R + '/ops/*.html')):
        n = os.path.basename(n); m = M.get(n, {})
        print(n.ljust(28), ' '.join('%s:%d(%s %s)' % (L, len(m[L]['all']), m[L]['main']['f'][6:], m[L]['main']['d']) if L in m else L + ':-' for L in LS))
