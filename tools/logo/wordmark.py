"""文字ロゴ「BVE JRE Shinkansen Project」を SVG で作る。
文字は Barlow Semi Condensed Bold の輪郭。「JRE」（または E だけ）を 200系の緑、Shinkansen の i の点をあさまの赤、Project の j の点を紫苑ブルー、t の横棒を朱鷺色で塗る。
使い方: python tools/logo/wordmark.py <font.woff2> <out.svg> <dark|light> [JRE|E]
"""
import sys
from fontTools.ttLib import TTFont
from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.recordingPen import DecomposingRecordingPen

TEXT = 'BVE JRE Shinkansen Project'
font, out, mode = sys.argv[1], sys.argv[2], sys.argv[3]
GREEN_PART = sys.argv[4] if len(sys.argv) > 4 else 'JRE'   # 'JRE' または 'E'
f = TTFont(font); gs = f.getGlyphSet(); cmap = f.getBestCmap(); hmtx = f['hmtx']
INK = '#FFFFFF' if mode == 'dark' else '#2A2D31'
C = {'red': '#DE0004', 'toki': '#F58D79', 'green': '#2DB34A' if mode == 'dark' else '#008000',
     'shion': '#5B78C6' if mode == 'dark' else '#1A2B5D'}
# どの文字のどこを塗るか: (文字の位置, 部分, 色)
def contours(g):
    rp = DecomposingRecordingPen(gs); gs[g].draw(rp)
    out, cur = [], []
    for op, a in rp.value:
        cur.append((op, a))
        if op in ('closePath', 'endPath'): out.append(cur); cur = []
    return out
def path(cs):
    p = SVGPathPen(gs)
    for c in cs:
        for op, a in c: getattr(p, op)(*a)
    return p.getCommands()

# 塗る場所: E は 2 文字目の E（JRE の E）、i は Shinkansen の i、j と t は Project
pos_E = TEXT.index('E', TEXT.index('JRE')); pos_i = TEXT.index('i'); pos_j = TEXT.index('j'); pos_t = TEXT.rindex('t')
x = 0; body = []; acc = []; defs = []
for n, ch in enumerate(TEXT):
    g = cmap[ord(ch)]; adv = hmtx[g][0]
    cs = contours(g)
    tr = f'translate({x} 0)'
    jre = range(TEXT.index('JRE'), TEXT.index('JRE') + 3) if GREEN_PART == 'JRE' else [TEXT.index('JRE') + 2]
    if n in (pos_i, pos_j) and len(cs) == 2:
        dot = max(cs, key=lambda c: max(p[1] for op, a in c for p in a))
        rest = [c for c in cs if c is not dot]
        body.append(f'<path transform="{tr}" d="{path(rest)}"/>')
        acc.append(f'<path transform="{tr}" fill="{C["red"] if n == pos_i else C["shion"]}" d="{path([dot])}"/>')
    elif n in jre:
        acc.append(f'<path transform="{tr}" fill="{C["green"]}" d="{path(cs)}"/>')
    else:
        d = path(cs)
        body.append(f'<path transform="{tr}" d="{d}"/>')
        if n == pos_t:  # t の横棒
            cid = f'c{n}'
            defs.append(f'<clipPath id="{cid}"><path transform="{tr}" d="{d}"/></clipPath>')
            acc.append(f'<rect clip-path="url(#{cid})" x="{x}" y="403" width="330" height="116" fill="{C["toki"]}"/>')
    x += adv
W = x; asc, desc = 760, -230
svg = (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 {-asc} {W} {asc - desc}">'
       f'<defs>{"".join(defs)}</defs><g transform="scale(1 -1)"><g fill="{INK}">{"".join(body)}</g>{"".join(acc)}</g></svg>')
open(out, 'w').write(svg); print(out, W)
