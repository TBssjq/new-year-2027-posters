# -*- coding: utf-8 -*-
"""B01 · 朱红巨字「元」—— 奢侈品新年海报的路子。

高级感的来源不是装饰，是三件事：
1. 颜色降饱和：酒红 #5E1A16 而不是正红，香槟金 #C8A96A 而不是明黄
2. 尺度对比：巨字占满画幅，小字缩到 3mm 级
3. 材质：细纸纹 + 极淡的箔金反光，不是塑料渐变

构图：元 字完整可读，占画面下 2/3；一道香槟金细线横穿两横之间的空白 = 地平线，
线上骑一枚小金日。上方留白里竖排两句诗，底部一行日期。
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from lib.kit import *
from lib.glyph import glyph, text_d

NAME = "B01_朱红巨字元"

BG = "#5E1A16"          # 酒红
BG_D = "#3E100E"
INK = "#16090A"
GOLD = "#C8A96A"        # 香槟金
GOLD_L = "#E6D2A0"
PAPER = "#F2EADC"

# ── 巨字「元」：思源宋 Heavy，完整显示，字宽约 1744 ──
GIANT = 1800
GX, GY = 96, 2389
d_yuan, bb, _ = glyph("元", "serif-heavy", None, GIANT, GX, GY)

HZ = 1269               # 金线：穿过元字两横之间的空白
SUN_CX, SUN_CY, SUN_R = 1560, 1269, 92

g_defs, g_id = grain_defs(seed=1101, tint=(0.20, 0.08, 0.06), strength=0.75, bias=-0.26)

DEFS = f'''<defs>
  <!-- 酒红地：中心略亮，四周沉下去 -->
  <radialGradient id="bg" cx="44%", cy="34%" r="92%">
    <stop offset="0"   stop-color="#7A231C"/>
    <stop offset=".45" stop-color="{BG}"/>
    <stop offset="1"   stop-color="{BG_D}"/>
  </radialGradient>
  <!-- 墨：带一点暖，不是纯黑 -->
  <linearGradient id="ink" x1="0" y1="0" x2="0.3" y2="1">
    <stop offset="0"   stop-color="#1E0C0B"/>
    <stop offset="1"   stop-color="#0C0505"/>
  </linearGradient>
  <!-- 箔金：横向有明暗变化，像烫金 -->
  <linearGradient id="foil" x1="0" y1="0" x2="1" y2="0">
    <stop offset="0"    stop-color="{GOLD}"/>
    <stop offset=".28"  stop-color="{GOLD_L}"/>
    <stop offset=".52"  stop-color="{GOLD}"/>
    <stop offset=".76"  stop-color="{GOLD_L}"/>
    <stop offset="1"    stop-color="{GOLD}"/>
  </linearGradient>
  <radialGradient id="sungold" cx="42%", cy="38%" r="68%">
    <stop offset="0"   stop-color="#F4E4B8"/>
    <stop offset=".55" stop-color="{GOLD_L}"/>
    <stop offset="1"   stop-color="{GOLD}"/>
  </radialGradient>
  {g_defs}
  {vignette_defs("vig", cx="48%", cy="40%", r="88%", start=".54", color="#000000", alpha=".42")}
</defs>'''


def body(anim=False):
    a = ' class="a"' if anim else ""
    p = []
    p.append(f'<rect width="{W}" height="{H}" fill="url(#bg)"/>')

    # ── 巨字「元」──
    p.append(f'<path id="yuan"{a} d="{d_yuan}" fill="url(#ink)"/>')

    # ── 金线地平线：横穿字腰 ──
    p.append(f'<rect id="hz"{a} x="-20" y="{HZ-3}" width="{W+40}" height="6" fill="url(#foil)"/>')

    # ── 金日：骑在金线上，底部被线切平 ──
    p.append(f'''<g id="sun"{a}>
      <g clip-path="url(#above)">
        <circle cx="{SUN_CX}" cy="{SUN_CY}" r="{SUN_R}" fill="url(#sungold)"/>
      </g>
    </g>''')

    # ── 顶部：极小的字距很大的标题 ──
    p.append(f'''<g id="top"{a} fill="{GOLD_L}">
      <text x="200" y="214" font-family="{SERIF_CN}" font-weight="500" font-size="46" letter-spacing="34">元旦</text>
      <text x="{W-200}" y="214" text-anchor="end" font-family="{SERIF_EN}" font-size="30" letter-spacing="14" opacity=".75">NEW YEAR&#8217;S DAY</text>
    </g>''')

    # ── 右侧竖排：细体，克制 ──
    p.append(vtext(1590, 360, "海日生残夜", 46, GOLD_L, SERIF_CN, 300, gap=1.36, cls="a" if anim else "", opacity=".82"))
    p.append(vtext(1664, 428, "江春入旧年", 46, GOLD_L, SERIF_CN, 300, gap=1.36, cls="a" if anim else "", opacity=".82"))

    # ── 底部：日期 + 农历 ──
    p.append(f'<line id="bl"{a} x1="200" y1="2640" x2="{W-200}" y2="2640" stroke="{GOLD}" stroke-width="2" opacity=".45"/>')
    p.append(f'''<g id="foot"{a} fill="{GOLD_L}">
      <text x="200" y="2740" font-family="{SERIF_EN}" font-weight="400" font-size="82" letter-spacing="6">2027.01.01</text>
      <text x="200" y="2812" font-family="{SERIF_CN}" font-size="36" letter-spacing="10" opacity=".8">星期五 · 丙午年十一月廿四</text>
      <text x="{W-200}" y="2740" text-anchor="end" font-family="{SERIF_CN}" font-weight="300" font-size="44" letter-spacing="20">新岁启封</text>
      <text x="{W-200}" y="2812" text-anchor="end" font-family="{SERIF_EN}" font-size="28" letter-spacing="12" opacity=".65">THE FIRST DAY</text>
    </g>''')

    # 纸纹 + 暗角
    p.append(f'<rect width="{W}" height="{H}" fill="url(#{g_id})" opacity=".45" style="mix-blend-mode:multiply"/>')
    p.append(f'<rect width="{W}" height="{H}" fill="url(#vig)"/>')
    return "\n".join(p)


def build_svg():
    return (f'<?xml version="1.0" encoding="UTF-8"?>\n'
            f'<svg xmlns="http://www.w3.org/2000/svg" width="20cm" height="30cm" '
            f'viewBox="0 0 {W} {H}">\n'
            f'<defs><clipPath id="above"><rect x="0" y="0" width="{W}" height="{HZ}"/></clipPath></defs>\n'
            f'{DEFS}\n{body(False)}\n</svg>\n')


ANIM = '''
  tl.from('#poster #yuan', {opacity:0, scale:1.06, transformOrigin:'40% 60%', duration:1.8, ease:'power4.out'})
    .from('#poster #hz',   {scaleX:0, transformOrigin:'0% 50%', duration:1.4, ease:'power3.inOut'}, '-=1.0')
    .from('#poster #sun',  {opacity:0, y:80, duration:1.2, ease:'power3.out'}, '-=0.8')
    .from('#poster #top',  {opacity:0, y:-20, duration:1.0}, '-=0.7')
    .from('#poster #bl',   {scaleX:0, transformOrigin:'0% 50%', duration:1.0}, '-=0.6')
    .from('#poster #foot', {opacity:0, y:24, duration:1.0}, '-=0.6');
'''


def build():
    here = os.path.dirname(os.path.abspath(__file__))
    out = os.path.join(os.path.dirname(here), "out")
    s = build_svg()
    open(os.path.join(out, "svg", NAME + ".svg"), "w", encoding="utf-8").write(s)
    inner = s.split("?>", 1)[1].replace('width="20cm" height="30cm"', "")
    open(os.path.join(out, "html", NAME + ".html"), "w", encoding="utf-8").write(
        html_shell(inner, "元旦 2027 · 朱红巨字元", "B01 朱红巨字元 · 20×30cm · 300dpi · RGB", extra_js=ANIM))
    open(os.path.join(out, "html", "_r_" + NAME + ".html"), "w", encoding="utf-8").write(render_html(s, BG))
    print("built", NAME)


if __name__ == "__main__":
    build()
