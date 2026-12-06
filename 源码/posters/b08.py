# -*- coding: utf-8 -*-
"""B08 · 撕历 —— 一页撕下来的日历，2027 年的第一页。

整张海报就是一张放大的日历页：顶部是撕口和装订孔，中间一个巨大的「1」，
右侧竖排「一月」，下方朱砂「元旦」。纸有厚度（投影），页边有毛边。

日历是最不需要解释的主体：一眼就知道是「1 月 1 日」。
配色只用纸白、墨、朱砂三色，暖灰做底。
"""
import os
import sys
import math
import random

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from lib.kit import *
from lib.glyph import glyph, text_d

NAME = "B08_撕历"

BG = "#D8CFC0"
BG_D = "#C2B8A6"
PAGE = "#FBF7EF"
PAGE_D = "#EDE6D6"
INK = "#1B1814"
RED = "#BE3220"

PW, PH = 1420, 1960            # 页面尺寸
CX, CY, ROT = 1000, 1450, -2.4

g_defs, g_id = grain_defs(seed=1808, tint=(0.34, 0.29, 0.21), strength=0.9, bias=-0.30)


def tear_edge(seed=3, amp=24, step=26):
    """顶部撕口：一条不规则的锯齿线。返回相对页面左上角的 path（向左上外侧封闭）。"""
    r = random.Random(seed)
    pts = []
    x = 0.0
    while x < PW:
        pts.append((x, r.uniform(-amp, amp)))
        x += step * r.uniform(0.6, 1.4)
    pts.append((PW, r.uniform(-amp, amp)))
    d = "M0,-60 " + " ".join("L%.1f,%.1f" % (px, py) for px, py in pts)
    return d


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
  <filter id="sh" x="-30%" y="-30%" width="160%" height="160%">
    <feGaussianBlur stdDeviation="46"/>
  </filter>
  {g_defs}
  {vignette_defs("vig", cx="50%", cy="46%", r="86%", start=".58", color="#4A3C26", alpha=".22")}
</defs>'''


def body(anim=False):
    a = ' class="a"' if anim else ""
    p = []
    p.append(f'<rect width="{W}" height="{H}" fill="url(#bg)"/>')

    # 墙面上一道极淡的斜光
    p.append(f'<path d="M0,0 L1200,0 L520,{H} L0,{H} Z" fill="#F4EEE2" opacity=".30"/>')

    # ── 日历页 ──
    pg = []
    # 投影
    pg.append(f'<rect x="30" y="52" width="{PW}" height="{PH}" fill="#5E543F" opacity=".34" filter="url(#sh)"/>')
    # 纸
    pg.append(f'<path d="{page_path()}" fill="url(#pageg)"/>')
    # 顶部装订带
    pg.append(f'<rect x="0" y="0" width="{PW}" height="150" fill="{PAGE_D}" opacity=".85"/>')
    pg.append(f'<path d="M0,150 H{PW}" stroke="{INK}" stroke-width="1.6" opacity=".30"/>')
    # 撕口（背景色压掉纸的上沿）+ 一道纸厚暗线
    pg.append(f'<path d="{tear_edge()}" fill="url(#bg)"/>')
    pg.append(f'<path d="{tear_edge()}" fill="none" stroke="#8A7E6A" stroke-width="2.2" opacity=".45" transform="translate(0,4)"/>')
    # 装订孔
    for bx in (PW * 0.28, PW * 0.72):
        pg.append(f'<circle cx="{bx:.0f}" cy="78" r="24" fill="{BG}"/>')
        pg.append(f'<circle cx="{bx:.0f}" cy="78" r="24" fill="none" stroke="{INK}" stroke-width="1.4" opacity=".22"/>')

    # 页眉：年份
    pg.append(f'<text x="{PW/2}" y="292" text-anchor="middle" font-family="{SERIF_EN}" font-size="76" '
              f'letter-spacing="26" fill="{INK}" opacity=".88">2027</text>')
    pg.append(f'<path d="M110,340 H{PW-110}" stroke="{INK}" stroke-width="2" opacity=".55"/>')

    # 巨大的「1」
    d1, bb1, _ = glyph("1", "playfair-black", None, 1100, PW / 2, 1092, anchor="middle")
    pg.append(f'<path d="{d1}" fill="{INK}"/>')

    # 右侧竖排：一月 / JANUARY
    pg.append(vtext_path(PW - 236, 420, "一月", 112, INK, key="serif-heavy", gap=1.16, opacity=".88"))
    pg.append(vtext(PW - 146, 448, "JANUARY", 33, INK, SERIF_EN, 400, gap=1.44, opacity=".62"))
    pg.append(f'<path d="M{PW-296},420 V1080" stroke="{INK}" stroke-width="1.4" opacity=".30"/>')

    # 左侧竖排：星期五
    pg.append(vtext_path(232, 420, "星期五", 76, INK, key="serif", wght=500, gap=1.30, opacity=".72"))

    # 页脚：元旦
    pg.append(f'<path d="M110,1196 H{PW-110}" stroke="{INK}" stroke-width="2" opacity=".55"/>')
    d_y, bb_y, _ = glyph("元", "serif-heavy", None, 196, PW / 2 - 128, 1490, anchor="middle")
    d_d, bb_d, _ = glyph("旦", "serif-heavy", None, 196, PW / 2 + 128, 1490, anchor="middle")
    pg.append(f'<path d="{d_y}" fill="{RED}"/><path d="{d_d}" fill="{RED}"/>')

    pg.append(f'<text x="{PW/2}" y="1650" text-anchor="middle" font-family="{SERIF_CN}" font-size="34" '
              f'letter-spacing="14" fill="{INK}" opacity=".66">丙午年十一月廿四 · 冬至后第十一日</text>')

    # 朱砂小印
    pg.append(f'<rect x="{PW-196}" y="1700" width="82" height="82" fill="{RED}" opacity=".92"/>')
    pg.append(f'<text x="{PW-155}" y="1759" text-anchor="middle" font-family="{SERIF_CN}" '
              f'font-weight="700" font-size="46" fill="{PAGE}">新</text>')

    p.append(f'<g id="page"{a} transform="translate({CX-PW/2},{CY-PH/2}) rotate({ROT} {PW/2} {PH/2})">'
             + "\n".join(pg) + '</g>')

    # ── 海报级文字：只在页面之外放两行 ──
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
    .from('#poster #top',  {opacity:0, y:-18, duration:1.0}, '-=0.9')
    .from('#poster #foot', {opacity:0, y:20, duration:1.0}, '-=0.8');
'''


def build():
    here = os.path.dirname(os.path.abspath(__file__))
    out = os.path.join(os.path.dirname(here), "out")
    s = build_svg()
    open(os.path.join(out, "svg", NAME + ".svg"), "w", encoding="utf-8").write(s)
    inner = s.split("?>", 1)[1].replace('width="20cm" height="30cm"', "")
    open(os.path.join(out, "html", NAME + ".html"), "w", encoding="utf-8").write(
        html_shell(inner, "元旦 2027 · 撕历", "B08 撕历 · 20×30cm · 300dpi · RGB", extra_js=ANIM))
    open(os.path.join(out, "html", "_r_" + NAME + ".html"), "w", encoding="utf-8").write(render_html(s, BG))
    print("built", NAME)


if __name__ == "__main__":
    build()
