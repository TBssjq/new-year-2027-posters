# -*- coding: utf-8 -*-
"""B04 · 编辑大标题 —— 杂志封面式的排版。

巨幅衬线标题被画框裁掉（只露出上半截），这在印刷品里叫「出血裁切」，
是奢侈品与时尚杂志最常用的手法：让你先看到形，再读到字。
「元旦」二字竖排在右下，用细宋体，和粗黑标题形成字重对比。
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from lib.kit import *
from lib.glyph import glyph, text_d

NAME = "B04_编辑大标题"

BG = "#1C2A26"          # 墨绿
BG_D = "#101917"
CREAM = "#EDE6D6"
GOLD = "#C8A96A"

# ── 巨幅衬线标题：三行，右侧出血 ──
d_l1, _, _ = text_d("NEW", "playfair-black", None, 520, -50, 560, tracking=-10)
d_l2, _, _ = text_d("YEAR", "playfair-black", None, 520, -50, 1050, tracking=-10)
d_l3, _, _ = text_d("2027", "playfair-black", None, 520, -50, 1540, tracking=-10)

# 竖排「元旦」
d_yuan, _, _ = glyph("元", "serif", 300, 300, 1640, 2120)
d_dan, _, _ = glyph("旦", "serif", 300, 300, 1640, 2440)

g_defs, g_id = grain_defs(seed=1401, tint=(0.14, 0.20, 0.16), strength=0.8, bias=-0.28)

DEFS = f'''<defs>
  <linearGradient id="bg" x1="0" y1="0" x2="0.25" y2="1">
    <stop offset="0"   stop-color="#243430"/>
    <stop offset=".5"  stop-color="{BG}"/>
    <stop offset="1"   stop-color="{BG_D}"/>
  </linearGradient>
  <linearGradient id="cream" x1="0" y1="0" x2="0" y2="1">
    <stop offset="0"   stop-color="#F6F0E2"/>
    <stop offset="1"   stop-color="#D8CFBA"/>
  </linearGradient>
  {g_defs}
  {vignette_defs("vig", cx="50%", cy="42%", r="88%", start=".56", color="#000000", alpha=".40")}
</defs>'''


def body(anim=False):
    a = ' class="a"' if anim else ""
    p = []
    p.append(f'<rect width="{W}" height="{H}" fill="url(#bg)"/>')

    # ── 巨幅标题 ──
    p.append(f'<g id="title"{a} fill="url(#cream)"><path d="{d_l1}"/><path d="{d_l2}"/><path d="{d_l3}"/></g>')

    # ── 一道香槟金细线，压在标题与信息之间 ──
    p.append(f'<rect id="rule"{a} x="200" y="1700" width="{W-400}" height="3" fill="{GOLD}"/>')

    # ── 竖排「元旦」 ──
    p.append(f'<g id="yd"{a} fill="{CREAM}"><path d="{d_yuan}"/><path d="{d_dan}"/></g>')

    # ── 左侧信息块 ──
    p.append(f'''<g id="info"{a} fill="{CREAM}">
      <text x="200" y="1880" font-family="{SERIF_CN}" font-weight="500" font-size="50" letter-spacing="22">元旦</text>
      <text x="200" y="1950" font-family="{SERIF_EN}" font-size="32" letter-spacing="12" opacity=".7">NEW YEAR&#8217;S DAY</text>
      <text x="200" y="2080" font-family="{SERIF_EN}" font-weight="400" font-size="96" letter-spacing="4">2027.01.01</text>
      <text x="200" y="2150" font-family="{SERIF_CN}" font-size="38" letter-spacing="10" opacity=".8">星期五 · 丙午年十一月廿四</text>
      <text x="200" y="2420" font-family="{SERIF_CN}" font-weight="300" font-size="40" letter-spacing="18" opacity=".75">新岁启封　万物起始</text>
    </g>''')

    # ── 朱印 ──
    p.append(f'''<g id="seal"{a} transform="translate(260,2560)">
      <rect x="-44" y="-44" width="88" height="88" rx="4" fill="#B8281A"/>
      <text x="0" y="-5" text-anchor="middle" font-family="{KAI}" font-size="36" fill="{CREAM}">丙</text>
      <text x="0" y="33" text-anchor="middle" font-family="{KAI}" font-size="36" fill="{CREAM}">午</text>
    </g>''')

    p.append(f'<rect width="{W}" height="{H}" fill="url(#{g_id})" opacity=".45" style="mix-blend-mode:multiply"/>')
    p.append(f'<rect width="{W}" height="{H}" fill="url(#vig)"/>')
    return "\n".join(p)


def build_svg():
    return (f'<?xml version="1.0" encoding="UTF-8"?>\n'
            f'<svg xmlns="http://www.w3.org/2000/svg" width="20cm" height="30cm" '
            f'viewBox="0 0 {W} {H}">\n{DEFS}\n{body(False)}\n</svg>\n')


ANIM = '''
  tl.from('#poster #title', {opacity:0, y:-60, duration:1.6, ease:'power4.out'})
    .from('#poster #rule',  {scaleX:0, transformOrigin:'0% 50%', duration:1.2, ease:'power3.inOut'}, '-=0.9')
    .from('#poster #yd',    {opacity:0, y:40, duration:1.2}, '-=0.7')
    .from('#poster #info',  {opacity:0, y:30, duration:1.2}, '-=0.8')
    .from('#poster #seal',  {opacity:0, scale:.7, duration:.9}, '-=0.6');
'''


def build():
    here = os.path.dirname(os.path.abspath(__file__))
    out = os.path.join(os.path.dirname(here), "out")
    s = build_svg()
    open(os.path.join(out, "svg", NAME + ".svg"), "w", encoding="utf-8").write(s)
    inner = s.split("?>", 1)[1].replace('width="20cm" height="30cm"', "")
    open(os.path.join(out, "html", NAME + ".html"), "w", encoding="utf-8").write(
        html_shell(inner, "元旦 2027 · 编辑大标题", "B04 编辑大标题 · 20×30cm · 300dpi · RGB", extra_js=ANIM))
    open(os.path.join(out, "html", "_r_" + NAME + ".html"), "w", encoding="utf-8").write(render_html(s, BG))
    print("built", NAME)


if __name__ == "__main__":
    build()
