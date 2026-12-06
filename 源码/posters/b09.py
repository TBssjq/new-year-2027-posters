# -*- coding: utf-8 -*-
"""B09 · 窗 —— 室内暗，窗外破晓。光是唯一的主角。

一扇竖长窗，窗棂把天光切成六块；同一束光落在地板上，被窗棂的影子重新切一遍。
窗台上一枝细枝的剪影伸进光里。文字只在暗部左侧竖排一行。

配色：墨绿黑（室内）→ 陶土粉 → 晨金（窗外）。全幅只有窗是亮的。
"""
import os
import sys
import math
import random

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from lib.kit import *
from lib.glyph import glyph, text_d

NAME = "B09_窗"

WALL_T = "#2A2E27"
WALL_B = "#1A1D18"
FLOOR = "#23261F"
FRAME = "#0C0E0B"
CREAM = "#EFE6D6"

# 窗
WX0, WX1 = 600, 1440
WY0, WY1 = 470, 1900
MULL = 26                      # 窗棂宽
VMID = (WX0 + WX1) / 2         # 竖棂位置
HROW = [WY0 + (WY1 - WY0) / 3, WY0 + (WY1 - WY0) * 2 / 3]   # 两道横棂

FLOOR_Y = 2190                 # 墙与地板的交线
SH = 0.28                      # 光斑水平斜率

g_defs, g_id = grain_defs(seed=1909, tint=(0.30, 0.28, 0.22), strength=0.9, bias=-0.30)


def ridge(seed, base, amp, n=7):
    r = random.Random(seed)
    pts = [(WX0 - 40, base), (WX1 + 40, base)]
    disp = amp
    for _ in range(n):
        new = [pts[0]]
        for i in range(len(pts) - 1):
            x0, y0 = pts[i]
            x1, y1 = pts[i + 1]
            new.append(((x0 + x1) / 2, (y0 + y1) / 2 + r.uniform(-disp, disp)))
            new.append((x1, y1))
        pts = new
        disp *= 0.5
    return pts


R1 = ridge(41, 1560, 120)
R2 = ridge(59, 1700, 100)

DEFS = f'''<defs>
  <linearGradient id="wall" x1="0" y1="0" x2="0.2" y2="1">
    <stop offset="0"   stop-color="{WALL_T}"/>
    <stop offset="1"   stop-color="{WALL_B}"/>
  </linearGradient>
  <linearGradient id="sky" x1="0" y1="0" x2="0" y2="1">
    <stop offset="0"    stop-color="#3B4468"/>
    <stop offset=".28"  stop-color="#8A6E82"/>
    <stop offset=".52"  stop-color="#D99A78"/>
    <stop offset=".74"  stop-color="#F2C489"/>
    <stop offset="1"    stop-color="#FBE7BE"/>
  </linearGradient>
  <linearGradient id="hill1" x1="0" y1="0" x2="0" y2="1">
    <stop offset="0" stop-color="#A88C94"/>
    <stop offset="1" stop-color="#D8B49A"/>
  </linearGradient>
  <linearGradient id="hill2" x1="0" y1="0" x2="0" y2="1">
    <stop offset="0" stop-color="#5E5068"/>
    <stop offset="1" stop-color="#8E7480"/>
  </linearGradient>
  <linearGradient id="cast" x1="0" y1="0" x2="0" y2="1">
    <stop offset="0"   stop-color="#F6DBA8" stop-opacity=".52"/>
    <stop offset="1"   stop-color="#E8B882" stop-opacity=".16"/>
  </linearGradient>
  <filter id="soft" x="-20%" y="-20%" width="140%" height="140%">
    <feGaussianBlur stdDeviation="9"/>
  </filter>
  <filter id="glowf" x="-40%" y="-40%" width="180%" height="180%">
    <feGaussianBlur stdDeviation="70"/>
  </filter>
  <clipPath id="winclip"><rect x="{WX0}" y="{WY0}" width="{WX1-WX0}" height="{WY1-WY0}"/></clipPath>
  {g_defs}
  {vignette_defs("vig", cx="50%", cy="42%", r="84%", start=".52", color="#020402", alpha=".46")}
</defs>'''


def cast_block(u0, u1, v0, v1):
    """窗上一块玻璃 (u0..u1, v0..v1) 投到地板上的四边形。"""
    def fy(v):
        return 2960.0 - (v - WY0) / (WY1 - WY0) * (2960.0 - FLOOR_Y - 10)
    def fx(u, y):
        return u + (y - FLOOR_Y) * SH
    y0, y1 = fy(v0), fy(v1)
    return "M%.1f,%.1f L%.1f,%.1f L%.1f,%.1f L%.1f,%.1f Z" % (
        fx(u0, y0), y0, fx(u1, y0), y0, fx(u1, y1), y1, fx(u0, y1), y1)


def body(anim=False):
    a = ' class="a"' if anim else ""
    p = []
    p.append(f'<rect width="{W}" height="{H}" fill="url(#wall)"/>')
    p.append(f'<rect x="0" y="{FLOOR_Y}" width="{W}" height="{H-FLOOR_Y}" fill="{FLOOR}"/>')
    p.append(f'<path d="M0,{FLOOR_Y} H{W}" stroke="#0C0E0B" stroke-width="3" opacity=".55"/>')

    # ── 窗外的光晕（溢到墙上）──
    p.append(f'<ellipse id="halo"{a} cx="{(WX0+WX1)/2}" cy="{(WY0+WY1)/2}" rx="620" ry="900" '
             f'fill="#F0C48C" opacity=".16" filter="url(#glowf)"/>')

    # ── 窗外 ──
    p.append(f'<g id="win"{a} clip-path="url(#winclip)">')
    p.append(f'<rect x="{WX0}" y="{WY0}" width="{WX1-WX0}" height="{WY1-WY0}" fill="url(#sky)"/>')
    p.append(f'<circle cx="{WX0+300}" cy="1425" r="58" fill="#FFF3D2" opacity=".94"/>')
    p.append(f'<circle cx="{WX0+300}" cy="1425" r="170" fill="#FFE2B0" opacity=".32" filter="url(#soft)"/>')
    p.append('<path d="M%s L%s Z" fill="url(#hill1)"/>' % (
        " L".join("%.1f,%.1f" % q for q in R1), f"{WX1+40},{WY1+10} {WX0-40},{WY1+10}"))
    p.append(f'<ellipse cx="{(WX0+WX1)/2}" cy="1640" rx="560" ry="60" fill="#F6D9B4" opacity=".55" filter="url(#soft)"/>')
    p.append('<path d="M%s L%s Z" fill="url(#hill2)"/>' % (
        " L".join("%.1f,%.1f" % q for q in R2), f"{WX1+40},{WY1+10} {WX0-40},{WY1+10}"))
    # 玻璃上的一点雾气
    p.append(f'<rect x="{WX0}" y="{WY0}" width="{WX1-WX0}" height="{WY1-WY0}" fill="#FFFFFF" opacity=".05"/>')
    p.append('</g>')

    # ── 窗框与窗棂 ──
    p.append(f'<g id="frame"{a} fill="{FRAME}">')
    p.append(f'<rect x="{WX0-34}" y="{WY0-34}" width="{WX1-WX0+68}" height="34"/>')
    p.append(f'<rect x="{WX0-34}" y="{WY1}" width="{WX1-WX0+68}" height="34"/>')
    p.append(f'<rect x="{WX0-34}" y="{WY0-34}" width="34" height="{WY1-WY0+68}"/>')
    p.append(f'<rect x="{WX1}" y="{WY0-34}" width="34" height="{WY1-WY0+68}"/>')
    p.append(f'<rect x="{VMID-MULL/2}" y="{WY0}" width="{MULL}" height="{WY1-WY0}"/>')
    for hy in HROW:
        p.append(f'<rect x="{WX0}" y="{hy-MULL/2:.0f}" width="{WX1-WX0}" height="{MULL}"/>')
    # 窗台
    p.append(f'<rect x="{WX0-90}" y="{WY1+34}" width="{WX1-WX0+180}" height="30"/>')
    p.append('</g>')

    # ── 窗台上的枝影 ──
    p.append(f'<g id="branch"{a} stroke="{FRAME}" fill="none" stroke-linecap="round">')
    p.append(f'<path d="M{WX0+150},{WY1+34} C{WX0+140},{WY1-180} {WX0+200},{WY1-420} {WX0+330},{WY1-640}" stroke-width="11"/>')
    p.append(f'<path d="M{WX0+196},{WY1-300} C{WX0+250},{WY1-400} {WX0+330},{WY1-450} {WX0+420},{WY1-470}" stroke-width="7"/>')
    p.append(f'<path d="M{WX0+255},{WY1-470} C{WX0+270},{WY1-560} {WX0+320},{WY1-640} {WX0+350},{WY1-720}" stroke-width="5"/>')
    p.append(f'<path d="M{WX0+330},{WY1-640} C{WX0+400},{WY1-700} {WX0+470},{WY1-720} {WX0+540},{WY1-712}" stroke-width="5"/>')
    p.append('</g>')
    p.append(f'<path id="vase"{a} d="M{WX0+110},{WY1+34} C{WX0+96},{WY1-40} {WX0+104},{WY1-110} {WX0+132},{WY1-140} '
             f'L{WX0+178},{WY1-140} C{WX0+206},{WY1-110} {WX0+214},{WY1-40} {WX0+200},{WY1+34} Z" fill="{FRAME}"/>')

    # ── 地板上的光斑：六块，被窗棂切开 ──
    p.append(f'<g id="cast"{a} fill="url(#cast)" filter="url(#soft)">')
    us = [(WX0, VMID - MULL / 2), (VMID + MULL / 2, WX1)]
    vs = [(HROW[1] + MULL / 2, WY1), (HROW[0] + MULL / 2, HROW[1] - MULL / 2), (WY0, HROW[0] - MULL / 2)]
    for (u0, u1) in us:
        for (v0, v1) in vs:
            p.append(f'<path d="{cast_block(u0, u1, v0, v1)}"/>')
    p.append('</g>')

    # ── 文字（只在暗部）──
    p.append(f'<g id="title"{a}>')
    p.append(vtext_path(250, 560, "元旦", 236, CREAM, key="serif-heavy", gap=1.12, opacity=".95"))
    p.append('</g>')
    p.append(f'<g id="sub"{a} fill="{CREAM}">')
    p.append(f'<path d="M384,586 V1560" stroke="{CREAM}" stroke-width="1.4" opacity=".34"/>')
    p.append(vtext(440, 612, "新岁启封万象更新", 35, CREAM, SERIF_CN, 400, gap=1.60, opacity=".74"))
    p.append('</g>')

    p.append(f'<g id="top"{a} fill="{CREAM}">')
    p.append(f'<text x="150" y="190" font-family="{SANS_EN}" font-size="25" letter-spacing="11" opacity=".58">2027 · 01 · 01</text>')
    p.append(f'<text x="{W-150}" y="190" text-anchor="end" font-family="{SERIF_EN}" font-style="italic" '
             f'font-size="32" opacity=".58">the first light</text>')
    p.append('</g>')

    p.append(f'<g id="foot"{a} fill="{CREAM}">')
    p.append(f'<text x="150" y="2100" font-family="{SERIF_EN}" font-size="30" letter-spacing="12" opacity=".58">NEW YEAR&#8217;S DAY</text>')
    p.append(f'<text x="{W-150}" y="2100" text-anchor="end" font-family="{SERIF_CN}" font-size="27" '
             f'letter-spacing="9" opacity=".58">丙午年十一月廿四</text>')
    p.append('</g>')

    p.append(f'<rect width="{W}" height="{H}" fill="url(#{g_id})" opacity=".55" style="mix-blend-mode:multiply"/>')
    p.append(f'<rect width="{W}" height="{H}" fill="url(#vig)"/>')
    return "\n".join(p)


def build_svg():
    return (f'<?xml version="1.0" encoding="UTF-8"?>\n'
            f'<svg xmlns="http://www.w3.org/2000/svg" width="20cm" height="30cm" '
            f'viewBox="0 0 {W} {H}">\n{DEFS}\n{body(False)}\n</svg>\n')


ANIM = '''
  tl.from('#poster #halo',  {opacity:0, scale:.7, transformOrigin:'50% 50%', duration:2.0, ease:'power2.out'})
    .from('#poster #win',   {opacity:0, duration:1.8, ease:'power2.out'}, '-=1.6')
    .from('#poster #frame', {opacity:0, duration:1.4}, '-=1.4')
    .from('#poster #branch',{opacity:0, x:26, duration:1.4, ease:'power3.out'}, '-=1.2')
    .from('#poster #vase',  {opacity:0, duration:1.0}, '-=1.2')
    .from('#poster #cast',  {opacity:0, y:-40, duration:2.0, ease:'power2.out'}, '-=1.4')
    .from('#poster #title', {opacity:0, y:36, duration:1.4, ease:'power4.out'}, '-=1.0')
    .from('#poster #sub',   {opacity:0, y:26, duration:1.2}, '-=1.0')
    .from('#poster #top',   {opacity:0, y:-16, duration:1.0}, '-=1.0')
    .from('#poster #foot',  {opacity:0, y:20, duration:1.0}, '-=0.9');
'''


def build():
    here = os.path.dirname(os.path.abspath(__file__))
    out = os.path.join(os.path.dirname(here), "out")
    s = build_svg()
    open(os.path.join(out, "svg", NAME + ".svg"), "w", encoding="utf-8").write(s)
    inner = s.split("?>", 1)[1].replace('width="20cm" height="30cm"', "")
    open(os.path.join(out, "html", NAME + ".html"), "w", encoding="utf-8").write(
        html_shell(inner, "元旦 2027 · 窗", "B09 窗 · 20×30cm · 300dpi · RGB", extra_js=ANIM))
    open(os.path.join(out, "html", "_r_" + NAME + ".html"), "w", encoding="utf-8").write(render_html(s, WALL_B))
    print("built", NAME)


if __name__ == "__main__":
    build()
