"""Make a GitHub-style link-card image (1200x630) for every page.

Run after the site is built (npm run build), from the site folder:
  python tools/og/build_cards.py
It reads _site/**/index.html (title, description, language, route colour),
writes src/assets/img/og/<lang>-<page>.jpg, then rebuild the site so the pages point at them.
Needs: pip install playwright pillow && playwright install chromium
"""
import asyncio, html, json, re, sys
from pathlib import Path
from PIL import Image

ROOT = Path(__file__).resolve().parents[2]
SITE = ROOT / '_site'
OUT = ROOT / 'src/assets/img/og'
FONTS = json.loads((ROOT / 'src/_data/site.json').read_text(encoding='utf-8'))['fonts']
LED = (ROOT / 'src/assets/img/led-asama-384.webp').as_uri()

# 路線ごとの色（帯の線, 帯の地）と下の行に出す路線名
ROUTE = {
    'nagano': ('#DE0004', '#1A2B5D', {'ja': '長野新幹線', 'en': 'Nagano Shinkansen'}),
    'joetsu': ('#F58D79', '#2A2D31', {'ja': '上越新幹線', 'en': 'Joetsu Shinkansen'}),
    'common': ('#008000', '#1A2B5D', {'ja': '長野新幹線・上越新幹線', 'en': 'Nagano & Joetsu Shinkansen'}),
}

def meta(h, prop):
    m = re.search(r'<meta (?:property|name)="%s" content="([^"]*)"' % re.escape(prop), h)
    return html.unescape(m.group(1)) if m else ''

def card(title, desc, lang, route):
    stripe, body, names = ROUTE.get(route, ROUTE['nagano'])
    links = ''.join(f'<link rel="stylesheet" href="{u}">' for u in FONTS)
    ja = lang == 'ja'
    sims = 'BVE Trainsim 6・OpenBVE' if ja else 'BVE Trainsim 6 / OpenBVE'
    rs = 25 if ja else 22
    mw = 1040 if route == 'joetsu' else 740
    led = '' if route == 'joetsu' else f'<img class="led" src="{LED}">'
    tsize = 64 if len(title) <= (14 if ja else 26) else 52
    return f'''<!doctype html><html lang="{lang}"><meta charset="utf-8">{links}<style>
*{{box-sizing:border-box}}body{{margin:0;width:1200px;height:630px;overflow:hidden;background:#FAFAF8;color:#2A2D31;
font-family:"BIZ UDPGothic",sans-serif;position:relative}}
.main{{position:absolute;left:80px;top:78px;width:{mw}px}}
.own{{font:600 32px "Barlow Semi Condensed","BIZ UDPGothic",sans-serif;color:#6B7076;letter-spacing:.01em}}
.ttl{{font-weight:700;font-size:{tsize}px;line-height:1.22;margin:10px 0 22px;display:-webkit-box;-webkit-line-clamp:2;-webkit-box-orient:vertical;overflow:hidden}}
.desc{{font-size:27px;line-height:1.55;color:#4A4F56;display:-webkit-box;-webkit-line-clamp:3;-webkit-box-orient:vertical;overflow:hidden}}
.led{{position:absolute;right:80px;top:84px;width:250px;border-radius:12px;box-shadow:0 0 0 1px rgba(0,0,0,.08)}}
.row{{position:absolute;left:80px;right:80px;bottom:104px;display:flex;gap:36px;font-size:{rs}px;color:#4A4F56;align-items:center}}
.row span{{display:flex;align-items:center;gap:12px;white-space:nowrap}}
.dot{{width:18px;height:18px;border-radius:50%;background:{stripe};flex:none}}
.row .dom{{margin-left:auto;font:600 25px "Barlow Semi Condensed",sans-serif;color:#6B7076}}
.bar{{position:absolute;left:0;right:0;bottom:0;height:20px;display:flex}}
.bar i{{display:block;height:100%}}
</style><body>
<div class="main"><div class="own">BVE JRE Shinkansen Project /</div>
<div class="ttl">{html.escape(title)}</div><div class="desc">{html.escape(desc)}</div></div>
{led}
<div class="row"><span><i class="dot"></i>{names[lang]}</span><span>{sims}</span></div>
<div class="bar"><i style="flex:5;background:{stripe}"></i><i style="flex:4;background:{body}"></i><i style="flex:1;background:#E7E5DF"></i></div>
</body></html>'''

async def main():
    from playwright.async_api import async_playwright
    OUT.mkdir(parents=True, exist_ok=True)
    pages = []
    for f in sorted(SITE.glob('*/**/index.html')):
        rel = f.parent.relative_to(SITE).as_posix()
        if not re.match(r'(ja|en)(/|$)', rel):
            continue
        h = f.read_text(encoding='utf-8')
        lang = rel.split('/')[0]
        route = (re.search(r'<body[^>]*data-route="([^"]+)"', h) or [None, 'nagano'])[1]
        title = meta(h, 'og:title')
        if rel in ('ja', 'en'):  # トップはサイト名を大きく
            title = meta(h, 'og:title')
        pages.append((rel.replace('/', '-'), title, meta(h, 'og:description'), lang, route))
    async with async_playwright() as p:
        b = await p.chromium.launch()
        pg = await b.new_page(viewport={'width': 1200, 'height': 630})
        for slug, title, desc, lang, route in pages:
            tmp = OUT / '_card.html'
            tmp.write_text(card(title, desc, lang, route), encoding='utf-8')
            await pg.goto(tmp.as_uri()); await pg.wait_for_timeout(700)
            png = OUT / f'{slug}.png'
            await pg.screenshot(path=str(png))
            Image.open(png).convert('RGB').save(OUT / f'{slug}.jpg', quality=86, optimize=True)
            png.unlink(); print(slug, route, title)
        (OUT / '_card.html').unlink(missing_ok=True)
        await b.close()

asyncio.run(main())
