"""Optional local PDF generation using installed Chromium, fonts and Playwright."""
from pathlib import Path
from playwright.sync_api import sync_playwright
import os,shutil

ROOT=Path(__file__).resolve().parents[1]
browser=os.environ.get('CHROME_BIN') or shutil.which('google-chrome') or shutil.which('chromium')
if not browser:
    raise RuntimeError('Select a Chromium executable with CHROME_BIN.')
with sync_playwright() as engine:
    b=engine.chromium.launch(executable_path=browser,headless=True,
        args=['--disable-gpu','--disable-background-networking','--disable-sync','--no-first-run'])
    p=b.new_page(offline=True)
    p.emulate_media(media='print')
    p.set_content((ROOT/'viewer'/'brief.html').read_text())
    p.evaluate('document.fonts.ready')
    gaps=p.evaluate("""()=>Array.from(document.querySelectorAll('article'),a=>
        a.querySelector('footer').getBoundingClientRect().top-a.querySelector('main').getBoundingClientRect().bottom)""")
    print('Space above the footers (px)',gaps)
    assert len(gaps)==6 and all(g>2 for g in gaps),'Check fonts or page fit'
    p.pdf(path=str(ROOT/'Research-Brief.pdf'),prefer_css_page_size=True,
          display_header_footer=False,print_background=True,tagged=True)
    b.close()

