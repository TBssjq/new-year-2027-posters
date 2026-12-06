# -*- coding: utf-8 -*-
"""B03 · 墨梅「元旦」—— 宋元折枝花鸟的路子。

一枝墨梅从右上斜入，红花数点，枝干用浓淡墨分出前后。
「元旦」二字用行楷，藏在枝下的留白里，不抢花的戏。
底部一行极小的日期。全幅只用三色：墨、朱砂、米纸。
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from lib.kit import *
from lib.glyph import glyph, text_d

NAME = "B03_墨梅元旦"

BG = "#F1EBDC"
INK = "#17130E"
RED = "#B8281A"

g_defs, g_id = grain_defs(seed=1301, tint=(0.32, 0.28, 0.18), strength=0.9, bias=-0.30)

DEFS = f'''<defs>
  <linearGradient id="bg" x1="0.1" y1="0" x2="0.35" y2="1">
    <stop offset="0"   stop-color="#F8F2E4"/>
    <stop offset=".55" stop-color="{BG}"/>
    <stop offset="1"   stop-color="#E2D9C2"/>
  </linearGradient>
  {g_defs}
  {vignette_defs("vig", cx="50%", cy="44%", r="88%", start=".60", color="#5A4420", alpha=".14")}
</defs>'''


def body(anim=False):
    a = ' class="a"' if anim else ""
    p = []
    p.append(f'<rect width="{W}" height="{H}" fill="url(#bg)"/>')

    # ── 墨梅：从右上斜入 ──
    p.append(f'<g id="plum"{a}>{plum_branch(2140, 60, 1150, 560, seed=11, color=INK, bloom=RED, sw=15, n=20)}</g>')
    # 第二枝：更淡的墨，远一层
    p.append(f'<g id="plum2"{a} opacity=".42">{plum_branch(2100, 320, 1500, 760, seed=23, color=INK, bloom=RED, sw=9, n=12)}</g>')

    # ── 元旦：行楷，藏在枝下留白 ──
    d_yuan, _, _ = glyph("元", "xingka", None, 430, 300, 1900)
    d_dan, _, _ = glyph("旦", "xingka", None, 430, 300, 2330)
    p.append(f'''<g id="words"{a} fill="{INK}">
      <path d="{d_yuan}"/>
      <path d="{d_dan}"/>
    </g>''')

    # ── 朱印 ──
    p.append(f'''<g id="seal"{a} transform="translate(430,2520)">
      <rect x="-46" y="-46" width="92" height="92" rx="4" fill="{RED}"/>
      <text x="0" y="-5" text-anchor="middle" font-family="{KAI}" font-size="37" fill="{BG}">丙</text>
      <text x="0" y="34" text-anchor="middle" font-family="{KAI}" font-size="37" fill="{BG}">午</text>
    </g>''')

    # ── 右侧竖排小字 ──
    p.append(vtext(1700, 1900, "新岁启封", 46, INK, SERIF_CN, 400, gap=1.36, cls="a" if anim else "", opacity=".78"))
    p.append(vtext(1770, 1960, "万物起始", 46, INK, SERIF_CN, 400, gap=1.36, cls="a" if anim else "", opacity=".78"))

    # ── 底部 ──
    p.append(f'<line id="bl"{a} x1="300" y1="2700" x2="{W-200}" y2="2700" stroke="{INK}" stroke-width="2" opacity=".35"/>')
    p.append(f'''<g id="foot"{a} fill="{INK}">
      <text x="300" y="2780" font-family="{SERIF_EN}" font-weight="400" font-size="70" letter-spacing="6">2027.01.01</text>
      <text x="{W-200}" y="2780" text-anchor="end" font-family="{SERIF_CN}" font-size="36" letter-spacing="10" opacity=".8">星期五 · 丙午年十一月廿四</text>
    </g>''')

    # ── 顶部 ──
    p.append(f'''<g id="top"{a} fill="{INK}">
      <text x="300" y="214" font-family="{SERIF_CN}" font-weight="500" font-size="46" letter-spacing="34">元旦</text>
      <text x="{W-200}" y="214" text-anchor="end" font-family="{SERIF_EN}" font-size="30" letter-spacing="14" opacity=".7">NEW YEAR&#8217;S DAY</text>
    </g>''')

    p.append(f'<rect width="{W}" height="{H}" fill="url(#{g_id})" opacity=".55" style="mix-blend-mode:multiply"/>')
    p.append(f'<rect width="{W}" height="{H}" fill="url(#vig)"/>')
    return "\n".join(p)


def build_svg():
    return (f'<?xml version="1.0" encoding="UTF-8"?>\n'
            f'<svg xmlns="http://www.w3.org/2000/svg" width="20cm" height="30cm" '
            f'viewBox="0 0 {W} {H}">\n{DEFS}\n{body(False)}\n</svg>\n')


ANIM = '''
  tl.from('#poster #plum2', {opacity:0, x:70, y:-40, duration:1.4, ease:'power3.out'})
    .from('#poster #plum',  {opacity:0, x:90, y:-60, duration:1.6, ease:'power3.out'}, '-=1.0')
    .from('#poster #words', {opacity:0, y:36, duration:1.3, ease:'power4.out'}, '-=0.8')
    .from('#poster #seal',  {opacity:0, scale:.7, duration:.9}, '-=0.6')
    .from('#poster #top',   {opacity:0, y:-18, duration:1.0}, '-=0.8')
    .from('#poster #bl',    {scaleX:0, transformOrigin:'0% 50%', duration:1.0}, '-=0.6')
    .from('#poster #foot',  {opacity:0, y:22, duration:1.0}, '-=0.6');
'''


def build():
    here = os.path.dirname(os.path.abspath(__file__))
    out = os.path.join(os.path.dirname(here), "out")
    s = build_svg()
    open(os.path.join(out, "svg", NAME + ".svg"), "w", encoding="utf-8").write(s)
    inner = s.split("?>", 1)[1].replace('width="20cm" height="30cm"', "")
    open(os.path.join(out, "html", NAME + ".html"), "w", encoding="utf-8").write(
        html_shell(inner, "元旦 2027 · 墨梅元旦", "B03 墨梅元旦 · 20×30cm · 300dpi · RGB", extra_js=ANIM))
    open(os.path.join(out, "html", "_r_" + NAME + ".html"), "w", encoding="utf-8").write(render_html(s, BG))
    print("built", NAME)


if __name__ == "__main__":
    build()
