"""PDF from the HTML that make_pdf.js writes with HTML_OUT=... (when Node playwright is not installed).
Usage: HTML_OUT=qr/_sheet.html node qr/make_pdf.js <FONTS>; python qr/pdf_py.py qr/_sheet.html"""
import sys, os
from playwright.sync_api import sync_playwright
src = os.path.abspath(sys.argv[1]); out = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'QR_kody_operacii.pdf')
with sync_playwright() as p:
    ch = os.path.join(os.environ.get('ProgramFiles', ''), 'Google', 'Chrome', 'Application', 'chrome.exe')
    b = p.chromium.launch(executable_path=ch if os.path.exists(ch) else None); pg = b.new_page()
    pg.set_content(open(src, encoding='utf8').read(), wait_until='load'); pg.evaluate('document.fonts.ready')
    pg.pdf(path=out, format='A4', print_background=True, prefer_css_page_size=True, display_header_footer=True,
           header_template='<span></span>',
           footer_template='<div style="font-size:8px;width:100%;text-align:center;color:#777"><span class="pageNumber"></span> / <span class="totalPages"></span></div>')
    b.close()
print('pdf', out)
