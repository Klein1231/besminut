# quick local figure preview for lab packs: python tools/lab_render.py NN-slug  -> /tmp/figs/NN-*.png (one contact sheet)
import json,sys,re,asyncio
from playwright.sync_api import sync_playwright
fn=sys.argv[1];d=json.load(open(f'/home/claude/besminut/courses/microprocessors-lab/{fn}.json'))
figs=[]
for p in d['lectures'][0]['parts']:figs+=re.findall(r'<figure>.*?</figure>',p,flags=re.S)
css='''body{background:#F1F2EE;color:#252B2A;font:14px sans-serif;margin:8px;width:384px}
:root{--surface:#FBFBF8;--muted:#6B7370;--accent:#21806F;--accent-soft:#DDEEE8}
svg{width:100%;display:block;background:#FBFBF8;border:1px solid #ddd;margin-top:10px}figcaption{font-size:11px;color:#6B7370}
.t-s{font-size:11px}.t-b{font-weight:600}.mu{fill:var(--muted)}.ac{fill:var(--accent)}.soft{fill:var(--accent-soft)}
.bx{fill:var(--surface);stroke:currentColor;stroke-width:1.2}.bxa{fill:var(--accent-soft);stroke:var(--accent);stroke-width:1.5}
.ln{fill:none;stroke:currentColor;stroke-width:1.4}.lna{fill:none;stroke:var(--accent);stroke-width:2}.dash{stroke-dasharray:4 4}
.hd{fill:currentColor}.hda{fill:var(--accent)}text{fill:currentColor}'''
html=f'<style>{css}</style>'+''.join(figs)
with sync_playwright() as p:
    b=p.chromium.launch();pg=b.new_page(viewport={'width':400,'height':800});pg.set_content(html)
    pg.screenshot(path=f'/tmp/fig_{fn}.png',full_page=True);b.close()
print(len(figs),'figures -> /tmp/fig_%s.png'%fn)
