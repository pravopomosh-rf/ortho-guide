# Photo-slideshow builder (etalon-like 2D overlays over ChatGPT photos, existing approved audio)
# usage: python3 build.py spec.json out.mp4
import json, sys, os, re, subprocess, html
from playwright.sync_api import sync_playwright

spec = json.load(open(sys.argv[1])); OUT = sys.argv[2]
W, H, FPS = 1080, 1920, 30
WD = os.path.join(os.path.dirname(os.path.abspath(OUT)), 'tmp_' + os.path.basename(OUT).replace('.mp4', ''))
os.makedirs(WD, exist_ok=True)

CSS = """

@font-face{font-family:NSA;src:url(%/tmp/claude-0/w/fonts/node_modules/@fontsource/noto-sans-arabic/files/noto-sans-arabic-arabic-400-normal.woff2%);font-weight:400}
@font-face{font-family:NSA;src:url(%/tmp/claude-0/w/fonts/node_modules/@fontsource/noto-sans-arabic/files/noto-sans-arabic-arabic-700-normal.woff2%);font-weight:700}
@font-face{font-family:Heebo;src:url(%/tmp/claude-0/w/fonts/node_modules/@fontsource/heebo/files/heebo-hebrew-400-normal.woff2%);font-weight:400}
@font-face{font-family:Heebo;src:url(%/tmp/claude-0/w/fonts/node_modules/@fontsource/heebo/files/heebo-hebrew-700-normal.woff2%);font-weight:700}
body.rtl{direction:rtl}
body.rtl .card{border-left:none;border-right:14px solid #2a9d8f}
body.rtl .card.red{border-right-color:#b3261e}
body.rtl .card li{padding-left:0;padding-right:46px}
body.rtl .card li:before{left:auto;right:0}
body.rtl .wm{right:auto;left:40px}
*{margin:0;padding:0;box-sizing:border-box}
html,body{width:1080px;height:1920px;background:transparent;font-family:Inter,Heebo,NSA,'DejaVu Sans',sans-serif}
.chip{position:absolute;left:64px;right:64px;top:120px;display:flex}
.chip span{background:#0f6e6e;color:#fff;font-weight:700;font-size:50px;line-height:1.2;padding:22px 36px;border-radius:28px;box-shadow:0 10px 30px rgba(0,0,0,.18)}
.chip.red span{background:#b3261e}
.card{position:absolute;left:56px;right:56px;bottom:330px;background:rgba(251,246,238,.96);border-radius:36px;padding:34px 40px;box-shadow:0 14px 40px rgba(0,0,0,.20);border-left:14px solid #2a9d8f}
.card.red{border-left-color:#b3261e}
.card li{list-style:none;font-size:42px;line-height:1.28;color:#1f2d2d;margin:10px 0;padding-left:46px;position:relative}
.card li:before{content:'';position:absolute;left:0;top:16px;width:22px;height:22px;border-radius:50%;background:#f4a261}
.card.red li:before{background:#b3261e}
.card li.go{font-weight:700;color:#b3261e}
.sub{position:absolute;left:40px;right:40px;bottom:90px;text-align:center}
.sub span{display:inline;background:rgba(20,30,30,.78);color:#fff;font-size:44px;line-height:1.5;padding:8px 18px;border-radius:14px;-webkit-box-decoration-break:clone;box-decoration-break:clone}
.wm{position:absolute;right:40px;bottom:30px;color:rgba(255,255,255,.7);font-size:26px}
.full{position:absolute;inset:0;background:#fbf6ee}
"""

import base64 as _b64
CSS = re.sub(r"url\(%([^%]+)%\)", lambda m: "url(data:font/woff2;base64," + _b64.b64encode(open(m.group(1),'rb').read()).decode() + ")", CSS)
def page(body):
    cls = 'rtl' if spec.get('rtl') else ''
    return f"<html><head><style>{CSS}</style></head><body class='{cls}'>{body}</body></html>"

def chunks(text, maxlen=70):
    sents = re.split(r'(?<=[.!?;:])\s+', text.strip())
    out = []
    for s in sents:
        words = s.split(); cur = ''
        for w in words:
            if len(cur) + len(w) + 1 > maxlen and cur:
                out.append(cur); cur = w
            else:
                cur = (cur + ' ' + w).strip()
        if cur: out.append(cur)
    return out

def dur(f):
    return float(subprocess.check_output(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', f]).decode().strip())

segs = []
with sync_playwright() as p:
    b = p.chromium.launch(); pg = b.new_page(viewport={'width': W, 'height': H})
    for i, sc in enumerate(spec['scenes']):
        D = dur(sc['audio']) + sc.get('pad', 0.6)
        red = ' red' if sc.get('red') else ''
        chip = f"<div class='chip{red}'><span>{html.escape(sc['title'])}</span></div>" if sc.get('title') else ''
        pos = sc.get('cardpos', 'bottom' if sc.get('photo') else 'top')
        poscss = (" style='top:330px;bottom:auto'" if sc.get('photo') else " style='top:520px;bottom:auto'") if pos == 'top' else ''
        full = "<div class='full'></div>" if not sc.get('photo') else ''
        pages = sc.get('pages') or [sc.get('bullets', [])]
        Dsp = dur(sc['audio'])
        # progressive reveal: each bullet gets a share of speech time; pages switch when their bullets start
        allb = [b for pg_ in pages for b in pg_]
        nb = max(1, len(allb)); step = Dsp / (nb + 0.5)
        cards = []  # (png, start, end)
        k = 0
        for pi, pb in enumerate(pages):
            for j in range(len(pb)):
                lis = ''.join(f"<li class='{'go' if x.startswith('!') else ''}'>{html.escape(x.lstrip('!'))}</li>" for x in pb[:j+1])
                card = f"<div class='card{red}'{poscss}><ul>{lis}</ul></div>"
                fn = f'{WD}/c{i}_{k}.png'; pg.set_content(page(full + chip + card)); pg.evaluate('document.fonts.ready'); pg.screenshot(path=fn, omit_background=True)
                st = (0.4 + sc['at'][k] * Dsp) if sc.get('at') else (0.4 + k * step)
                cards.append([fn, st, None]); k += 1
        if not cards:
            fn = f'{WD}/c{i}_0.png'; pg.set_content(page(full + chip)); pg.screenshot(path=fn, omit_background=True); cards.append([fn, 0.3, None])
        for a in range(len(cards)):
            cards[a][2] = cards[a+1][1] if a + 1 < len(cards) else D + 1
        # subtitle pngs
        txt_ = sc['text']
        for a_, b_ in spec.get('subfix', {}).items(): txt_ = txt_.replace(a_, b_)
        subs = chunks(txt_)
        tot = sum(len(s) for s in subs); t = 0.15; subfiles = []
        speech = D - sc.get('pad', 0.6)
        for j, s in enumerate(subs):
            d = speech * len(s) / tot
            pg.set_content(page(f"<div class='sub'><span>{html.escape(s)}</span></div><div class='wm'>{html.escape(spec.get('wm',''))}</div>")); pg.evaluate('document.fonts.ready')
            fn = f'{WD}/s{i}_{j}.png'; pg.screenshot(path=fn, omit_background=True)
            subfiles.append((fn, t, t + d)); t += d
        # compose scene
        inputs = []; filt = []
        if sc.get('photo'):
            inputs += ['-loop', '1', '-t', f'{D}', '-i', sc['photo']]
            z = sc.get('zoom', 'in')
            zexpr = "1.0+0.06*on/({n})" if z == 'in' else "1.06-0.06*on/({n})"
            n = int(D * FPS)
            filt.append(f"[0:v]scale={W*2}:{H*2}:force_original_aspect_ratio=increase,crop={W*2}:{H*2},zoompan=z='{zexpr.format(n=n)}':x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':d=1:s={W}x{H}:fps={FPS}" + (",boxblur=18:2" if sc.get('blur') else '') + "[bg]")
        else:
            inputs += ['-f', 'lavfi', '-t', f'{D}', '-i', f'color=c=0xfbf6ee:s={W}x{H}:r={FPS}']
            filt.append('[0:v]null[bg]')
        idx = 1
        if sc.get('photo2'):
            n2 = int(D * FPS)
            inputs += ['-loop', '1', '-t', f'{D}', '-i', sc['photo2']]
            filt.append(f"[1:v]scale={W*2}:{H*2}:force_original_aspect_ratio=increase,crop={W*2}:{H*2},zoompan=z='1.0+0.05*on/({n2})':x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':d=1:s={W}x{H}:fps={FPS}[p2]")
            t2 = sc.get('p2at', 0.6) * D
            filt.append(f"[bg][p2]overlay=0:0:enable='gte(t,{t2:.2f})'[bgx]")
            last = 'bgx'; idx = 2
        else:
            last = 'bg'
        for k, (fn, a, e) in enumerate(cards):
            inputs += ['-loop', '1', '-t', f'{D}', '-i', fn]
            filt.append(f"[{last}][{idx}:v]overlay=0:0:enable='between(t,{a:.2f},{e:.2f})'[c{k}]"); last = f'c{k}'; idx += 1
        for k, (fn, a, e) in enumerate(subfiles):
            inputs += ['-loop', '1', '-t', f'{D}', '-i', fn]
            filt.append(f"[{last}][{idx}:v]overlay=0:0:enable='between(t,{a:.2f},{e:.2f})'[w{k}]"); last = f'w{k}'; idx += 1
        filt.append(f"[{last}]fade=t=in:st=0:d=0.35:color=0xfbf6ee,fade=t=out:st={D-0.35:.2f}:d=0.35:color=0xfbf6ee[vf]"); last = 'vf'
        ai = idx
        inputs += ['-i', sc['audio']]
        filt.append(f"[{ai}:a]apad=pad_dur={sc.get('pad',0.6)},atrim=0:{D},afade=t=in:d=0.05[a]")
        seg = f'{WD}/seg{i}.mp4'
        cmd = ['ffmpeg', '-v', 'error', '-y'] + inputs + ['-filter_complex', ';'.join(filt), '-map', f'[{last}]', '-map', '[a]', '-t', f'{D}',
               '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '20', '-pix_fmt', 'yuv420p', '-r', str(FPS), '-c:a', 'aac', '-b:a', '128k', '-ar', '48000', '-ac', '2', seg]
        subprocess.run(cmd, check=True); segs.append(seg); print('scene', i, round(D, 1), flush=True)
    b.close()
lst = f'{WD}/list.txt'; open(lst, 'w').write(''.join(f"file '{s}'\n" for s in segs))
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'concat', '-safe', '0', '-i', lst, '-c', 'copy', '-movflags', '+faststart', OUT], check=True)
print('OK', OUT, dur(OUT))
