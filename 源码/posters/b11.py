# -*- coding: utf-8 -*-
"""B11 · 撕历一角 —— 把「撕历」的具象和「一角」的留白合到一张。

融合思路：日历页是主体（一眼能看懂是 1 月 1 日），页面内容用南宋「一角」的语言重排。

- 页面外形、撕口、装订孔、纸厚投影来自 B08 撕历
- 巨大的「1」压在页面左上，右侧竖排「一月」
- 页面右下角一笔枯墨横画冲破页边（飞白），笔上骑一枚朱砂点，旁边一方朱文小印
- 「元旦」不再是大红字，缩成三行极小的字藏进左下留白
- 对角线平衡：左上「1」/ 右下枯笔 —— 这正是马远「一角」的精髓

配色仍是三色：纸白、墨、朱砂，暖灰做底。
"""
import os
import sys
import math
import random

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from lib.kit import *
from lib.glyph import glyph, text_d

NAME = "B11_撕历一角"

BG = "#D8CFC0"
BG_D = "#C2B8A6"
PAGE = "#FBF7EF"
PAGE_D = "#EDE6D6"
INK = "#14110D"
RED = "#C2351D"

PW, PH = 1420, 1960            # 页面尺寸
CX, CY, ROT = 1000, 1450, -2.4

# ── 枯笔横画（页面局部坐标，右下角，冲破右页边）──
SX0, SY0 = 600, 1545           # 起笔
SX1, SY1 = 1560, 1625          # 收笔（超出页面右缘 PW=1420，被页面裁掉）
# ── 朱砂点：骑在笔上偏左 ──
PX, PY, PR = 1010, 1452, 72

g_defs, g_id = grain_defs(seed=2111, tint=(0.34, 0.29, 0.21), strength=0.9, bias=-0.30)

# 飞白：稀疏的横向丝缕（阈值收紧 → 只留约 25% 面积）
FEIBAI = f'''<filter id="feibai" x="-2%" y="-30%" width="104%" height="160%">
    <feTurbulence type="fractalNoise" baseFrequency="0.0022 0.16" numOctaves="4" seed="223" result="f"/>
    <feColorMatrix in="f" type="matrix" values="0 0 0 0 0  0 0 0 0 0  0 0 0 0 0  0 0 0 16 -9.6" result="fa"/>
    <feComposite in="SourceGraphic" in2="fa" operator="in"/>
  </filter>
  <filter id="feibai2" x="-2%" y="-30%" width="104%" height="160%">
    <feTurbulence type="fractalNoise" baseFrequency="0.004 0.42" numOctaves="3" seed="241" result="f"/>
    <feColorMatrix in="f" type="matrix" values="0 0 0 0 0  0 0 0 0 0  0 0 0 0 0  0 0 0 20 -13.5" result="fa"/>
    <feComposite in="SourceGraphic" in2="fa" operator="in"/>
  </filter>'''


def tear_edge(seed=3, amp=24, step=26):
    """顶部撕口：一条不规则的锯齿线。"""
    r = random.Random(seed)
    pts = []
    x = 0.0
    while x < PW:
        pts.append((x, r.uniform(-amp, amp)))
        x += step * r.uniform(0.6, 1.4)
    pts.append((PW, r.uniform(-amp, amp)))
    return "M0,-60 " + " ".join("L%.1f,%.1f" % (px, py) for px, py in pts)


def page_path():
    """页面外形：左侧齐边，右侧与底部带极轻的手工毛边。"""
    r = random.Random(11)
    d = "M0,0 "
    x = 0.0
    while x < PW:
        x += r.uniform(40, 90)
        d += "L%.1f,%.1f " % (min(x, PW), r.uniform(-3.5, 3.5))
    d += "L%d,%d " % (PW, 0)
    y = 0.0
    while y < PH:
        y += r.uniform(40, 100)
        d += "L%.1f,%.1f " % (PW + r.uniform(-3.5, 3.5), min(y, PH))
    d += "L%d,%d " % (PW, PH)
    x = PW
    while x > 0:
        x -= r.uniform(40, 100)
        d += "L%.1f,%.1f " % (max(x, 0), PH + r.uniform(-3.5, 3.5))
    d += "L0,%d Z" % PH
    return d


def stroke_path():
    """枯笔横画：起笔重顿、中段饱满、收笔提锋出画。"""
    return (f"M{SX0},{SY0+10} "
            f"C{SX0-14},{SY0-52} {SX0+40},{SY0-96} {SX0+150},{SY0-98} "
            f"C{SX0+420},{SY0-96} {SX0+820},{SY0-70} {SX0+1160},{SY0-52} "
            f"L{SX1},{SY1-46} "
            f"L{SX1},{SY1+30} "
            f"C{SX0+1000},{SY0+74} {SX0+520},{SY0+92} {SX0+180},{SY0+96} "
            f"C{SX0+70},{SY0+98} {SX0+10},{SY0+70} {SX0},{SY0+10} Z")


DEFS = f'''<defs>
  <linearGradient id="bg" x1="0" y1="0" x2="0.3" y2="1">
    <stop offset="0"   stop-color="#E2DACC"/>
    <stop offset=".6"  stop-color="{BG}"/>
    <stop offset="1"   stop-color="{BG_D}"/>
  </linearGradient>
  <linearGradient id="pageg" x1="0.1" y1="0" x2="0.4" y2="1">
    <stop offset="0"   stop-color="#FEFCF6"/>
    <stop offset=".55" stop-color="{PAGE}"/>
    <stop offset="1"   stop-color="#F1EADC"/>
  </linearGradient>
  <!-- 墨色：起笔浓、收笔淡 -->
  <linearGradient id="ink" x1="0" y1="0" x2="1" y2="0">
    <stop offset="0"   stop-color="#0B0906"/>
    <stop offset=".5"  stop-color="#18130F"/>
    <stop offset="1"   stop-color="#2E2720"/>
  </linearGradient>
  <!-- 飞白遮罩：左端几乎无飞白，右端（收笔）飞白最重。颜色取页面色 -->
  <linearGradient id="fbGrad" x1="0" y1="0" x2="1" y2="0">
    <stop offset="0"    stop-color="{PAGE}" stop-opacity="0"/>
    <stop offset=".22"  stop-color="{PAGE}" stop-opacity=".25"/>
    <stop offset=".62"  stop-color="{PAGE}" stop-opacity=".9"/>
    <stop offset="1"    stop-color="{PAGE}" stop-opacity="1"/>
  </linearGradient>
  <radialGradient id="cinnabar" cx="42%" cy="36%" r="72%">
    <stop offset="0"   stop-color="#D94E30"/>
    <stop offset=".6"  stop-color="{RED}"/>
    <stop offset="1"   stop-color="#A82616"/>
  </radialGradient>
  <filter id="sh" x="-30%" y="-30%" width="160%" height="160%">
    <feGaussianBlur stdDeviation="46"/>
  </filter>
  <filter id="bloom" x="-10%" y="-60%" width="120%" height="220%">
    <feGaussianBlur stdDeviation="26"/>
  </filter>
  {FEIBAI}
  <clipPath id="pclip"><path d="{page_path()}"/></clipPath>
  <clipPath id="sclip"><path d="{stroke_path()}"/></clipPath>
  {g_defs}
  {vignette_defs("vig", cx="50%", cy="46%", r="86%", start=".58", color="#4A3C26", alpha=".22")}
</defs>'''


def body(anim=False):
    a = ' class="a"' if anim else ""
    p = []
    p.append(f'<rect width="{W}" height="{H}" fill="url(#bg)"/>')
    p.append(f'<path d="M0,0 L1200,0 L520,{H} L0,{H} Z" fill="#F4EEE2" opacity=".30"/>')

    # ── 日历页 ──
    pg = []
    # 投影
    pg.append(f'<rect x="30" y="52" width="{PW}" height="{PH}" fill="#5E543F" opacity=".34" filter="url(#sh)"/>')
    # 纸
    pg.append(f'<path d="{page_path()}" fill="url(#pageg)"/>')

    # 页面内的一切都裁在纸形里
    inner = []
    # 顶部装订带
    inner.append(f'<rect x="0" y="0" width="{PW}" height="150" fill="{PAGE_D}" opacity=".85"/>')
    inner.append(f'<path d="M0,150 H{PW}" stroke="{INK}" stroke-width="1.6" opacity=".30"/>')
    # 装订孔
    for bx in (PW * 0.28, PW * 0.72):
        inner.append(f'<circle cx="{bx:.0f}" cy="78" r="24" fill="{BG}"/>')
        inner.append(f'<circle cx="{bx:.0f}" cy="78" r="24" fill="none" stroke="{INK}" stroke-width="1.4" opacity=".22"/>')

    # 页眉：年份
    inner.append(f'<text x="{PW/2}" y="292" text-anchor="middle" font-family="{SERIF_EN}" font-size="70" '
                 f'letter-spacing="24" fill="{INK}" opacity=".86">2027</text>')
    inner.append(f'<path d="M110,340 H{PW-110}" stroke="{INK}" stroke-width="2" opacity=".50"/>')

    # 巨大的「1」：压在左上
    d1, _, _ = glyph("1", "playfair-black", None, 940, 600, 1140, anchor="middle")
    inner.append(f'<path d="{d1}" fill="{INK}"/>')

    # 右侧竖排：一月 / JANUARY
    inner.append(vtext_path(PW - 236, 420, "一月", 104, INK, key="serif-heavy", gap=1.16, opacity=".86"))
    inner.append(vtext(PW - 146, 446, "JANUARY", 32, INK, SERIF_EN, 400, gap=1.44, opacity=".60"))
    inner.append(f'<path d="M{PW-296},420 V1040" stroke="{INK}" stroke-width="1.4" opacity=".28"/>')

    # ── 墨晕（极淡，笔触下方）──
    inner.append(f'<path d="{stroke_path()}" fill="{INK}" opacity=".12" filter="url(#bloom)"/>')
    # ── 枯笔横画：先铺墨，再按飞白遮罩挖出丝缕 ──
    inner.append('<g id="stroke">')
    inner.append(f'<path d="{stroke_path()}" fill="url(#ink)"/>')
    inner.append('<g clip-path="url(#sclip)">')
    inner.append(f'<rect x="{SX0-40}" y="{SY0-160}" width="{SX1-SX0+80}" height="340" fill="url(#fbGrad)" filter="url(#feibai)"/>')
    inner.append(f'<rect x="{SX0-40}" y="{SY0-160}" width="{SX1-SX0+80}" height="340" fill="url(#fbGrad)" filter="url(#feibai2)" opacity=".7"/>')
    inner.append('</g></g>')

    # ── 朱砂点 ──
    inner.append(f'<circle cx="{PX}" cy="{PY}" r="{PR}" fill="url(#cinnabar)"/>')
    inner.append(f'<circle cx="{PX}" cy="{PY}" r="{PR+28}" fill="{RED}" opacity=".09" filter="url(#bloom)"/>')

    # ── 朱文小印：笔的左端上方 ──
    inner.append(f'''<g id="seal" transform="translate({SX0+128},{SY0-118})">
      <rect x="-30" y="-30" width="60" height="60" rx="3" fill="{RED}"/>
      <text x="0" y="-3" text-anchor="middle" font-family="{KAI}" font-size="25" fill="{PAGE}">丙</text>
      <text x="0" y="24" text-anchor="middle" font-family="{KAI}" font-size="25" fill="{PAGE}">午</text>
    </g>''')

    # ── 极小的字：藏在左下留白 ──
    inner.append(f'''<g id="txt" fill="{INK}">
      <text x="110" y="1722" font-family="{SERIF_CN}" font-weight="500" font-size="40" letter-spacing="16">元旦</text>
      <text x="110" y="1774" font-family="{SERIF_CN}" font-size="26" letter-spacing="10" opacity=".7">二〇二七 · 星期五</text>
      <text x="110" y="1820" font-family="{SERIF_CN}" font-size="26" letter-spacing="10" opacity=".7">丙午年十一月廿四</text>
    </g>''')

    pg.append('<g clip-path="url(#pclip)">' + "\n".join(inner) + '</g>')

    # 撕口：背景色压掉纸的上沿 + 一道纸厚暗线
    pg.append(f'<path d="{tear_edge()}" fill="url(#bg)"/>')
    pg.append(f'<path d="{tear_edge()}" fill="none" stroke="#8A7E6A" stroke-width="2.2" opacity=".45" transform="translate(0,4)"/>')

    p.append(f'<g id="page"{a} transform="translate({CX-PW/2},{CY-PH/2}) rotate({ROT} {PW/2} {PH/2})">'
             + "\n".join(pg) + '</g>')

    # ── 海报级文字：页面之外只有两行 ──
    p.append(f'<g id="top"{a} fill="{INK}">')
    p.append(f'<text x="150" y="190" font-family="{SANS_EN}" font-size="25" letter-spacing="11" opacity=".55">NEW YEAR&#8217;S DAY</text>')
    p.append(f'<text x="{W-150}" y="190" text-anchor="end" font-family="{SERIF_EN}" font-style="italic" '
             f'font-size="34" opacity=".62">the first page</text>')
    p.append('</g>')

    p.append(f'<g id="foot"{a} fill="{INK}">')
    p.append(f'<text x="150" y="{H-140}" font-family="{SANS_EN}" font-size="25" letter-spacing="11" opacity=".55">01 / 01 / 2027</text>')
    p.append(f'<text x="{W-150}" y="{H-140}" text-anchor="end" font-family="{SERIF_CN}" font-size="27" '
             f'letter-spacing="9" opacity=".55">二〇二七年 · 元旦</text>')
    p.append('</g>')

    p.append(f'<rect width="{W}" height="{H}" fill="url(#{g_id})" opacity=".60" style="mix-blend-mode:multiply"/>')
    p.append(f'<rect width="{W}" height="{H}" fill="url(#vig)"/>')
    return "\n".join(p)


def build_svg():
    return (f'<?xml version="1.0" encoding="UTF-8"?>\n'
            f'<svg xmlns="http://www.w3.org/2000/svg" width="20cm" height="30cm" '
            f'viewBox="0 0 {W} {H}">\n{DEFS}\n{body(False)}\n</svg>\n')


ANIM = '''
  tl.from('#poster #page', {opacity:0, y:90, rotation:-7, duration:1.5, ease:'power4.out'})
    .from('#poster #stroke',{scaleX:0, transformOrigin:'0% 50%', duration:2.0, ease:'power2.inOut'}, '-=0.6')
    .from('#poster #seal',  {opacity:0, scale:.6, duration:.8}, '-=0.6')
    .from('#poster #txt',   {opacity:0, y:16, duration:1.2}, '-=0.6')
    .from('#poster #top',   {opacity:0, y:-18, duration:1.0}, '-=0.9')
    .from('#poster #foot',  {opacity:0, y:20, duration:1.0}, '-=0.8');
'''


def build():
    here = os.path.dirname(os.path.abspath(__file__))
    out = os.path.join(os.path.dirname(here), "out")
    s = build_svg()
    open(os.path.join(out, "svg", NAME + ".svg"), "w", encoding="utf-8").write(s)
    inner = s.split("?>", 1)[1].replace('width="20cm" height="30cm"', "")
    open(os.path.join(out, "html", NAME + ".html"), "w", encoding="utf-8").write(
        html_shell(inner, "元旦 2027 · 撕历一角", "B11 撕历一角 · 20×30cm · 300dpi · RGB", extra_js=ANIM))
    open(os.path.join(out, "html", "_r_" + NAME + ".html"), "w", encoding="utf-8").write(render_html(s, BG))
    print("built", NAME)


if __name__ == "__main__":
    build()
