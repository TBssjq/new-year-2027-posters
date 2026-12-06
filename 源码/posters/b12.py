# -*- coding: utf-8 -*-
"""B12 · 元旦二字 —— 一张会读出「元旦」两个字的日历。

字谜：
- 长方形的日历页 = 「旦」字的「日」
- 日历页里那道横线（装订带的下沿）= 「日」中间那一横
- 日历下面一道枯墨长横 = 「旦」字的「一」
- 日历页里写一个艺术体的「元」

于是整张图读作「元旦」。

「元」用汉隶（SIMLI）：扁、宽、蚕头燕尾，横向舒展，正好和竖长的「日」对冲；
「旦」的笔画用墨，「元」用朱砂——两种颜色把「元」和「旦」分开，读者一眼就能拆开读。

为了「旦」的结构成立，日历页不倾斜（横和矩形必须平行）；生气交给枯笔横画本身。
"""
import os
import sys
import math
import random

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from lib.kit import *
from lib.glyph import glyph, text_d

NAME = "B12_元旦二字"

# 配色学参考图：墨绿大底 + 纸白 + 朱砂 + 香槟金（参考图2 绿底白字、图4 米黄配红）
BG = "#1E3A2E"
BG_D = "#0F2119"
PAGE = "#FBF7EF"
PAGE_D = "#EAE2D0"
INK = "#14110D"
RED = "#C2351D"
GOLD = "#C9A96B"
GOLD_L = "#E8D5A6"
CREAM = "#F1EBDD"

# ── 日历页 = 「日」 ──
PX0, PX1 = 420, 1580
PY0, PY1 = 380, 1980
PW, PH = PX1 - PX0, PY1 - PY0
MID_Y = 892                 # 「日」的中横（装订带下沿）

# ── 底横 = 「旦」的「一」 ──
HX0, HX1, HYC, HTH = 250, 1750, 2190, 112

g_defs, g_id = grain_defs(seed=2212, tint=(0.34, 0.29, 0.21), strength=0.9, bias=-0.30)

# 飞白：稀疏的横向丝缕
FEIBAI = f'''<filter id="feibai" x="-2%" y="-30%" width="104%" height="160%">
    <feTurbulence type="fractalNoise" baseFrequency="0.0022 0.16" numOctaves="4" seed="223" result="f"/>
    <feColorMatrix in="f" type="matrix" values="0 0 0 0 0  0 0 0 0 0  0 0 0 0 0  0 0 0 16 -9.6" result="fa"/>
    <feComposite in="SourceGraphic" in2="fa" operator="in"/>
  </filter>
  <filter id="feibai2" x="-2%" y="-30%" width="104%" height="160%">
    <feTurbulence type="fractalNoise" baseFrequency="0.004 0.42" numOctaves="3" seed="241" result="f"/>
    <feColorMatrix in="f" type="matrix" values="0 0 0 0 0  0 0 0 0 0  0 0 0 0 0  0 0 0 20 -13.5" result="fa"/>
    <feComposite in="SourceGraphic" in2="fa" operator="in"/>
  </filter>
  <!-- 拓片石花：细密的横向丝缕，从朱砂上「挖掉」透出纸色（不是往上盖，否则字会变粉） -->
  <filter id="stone" x="-2%" y="-2%" width="104%" height="104%">
    <feTurbulence type="fractalNoise" baseFrequency="0.006 0.30" numOctaves="4" seed="317" result="n"/>
    <feColorMatrix in="n" type="matrix" values="0 0 0 0 0  0 0 0 0 0  0 0 0 0 0  0 0 0 22 -16" result="na"/>
    <feComposite in="SourceGraphic" in2="na" operator="out"/>
  </filter>
  <filter id="stone2" x="-2%" y="-2%" width="104%" height="104%">
    <feTurbulence type="fractalNoise" baseFrequency="0.11" numOctaves="3" seed="353" result="n2"/>
    <feColorMatrix in="n2" type="matrix" values="0 0 0 0 0  0 0 0 0 0  0 0 0 0 0  0 0 0 26 -19.5" result="na2"/>
    <feComposite in="SourceGraphic" in2="na2" operator="out"/>
  </filter>
  <!-- 纸面喷溅：细小墨点 -->
  <filter id="speck" x="0" y="0" width="100%" height="100%">
    <feTurbulence type="fractalNoise" baseFrequency="0.9" numOctaves="2" seed="409" result="s"/>
    <feColorMatrix in="s" type="matrix" values="0 0 0 0 0.08  0 0 0 0 0.07  0 0 0 0 0.05  0 0 0 22 -15.5"/>
  </filter>'''


def tear_edge(seed=3, amp=24, step=26):
    """顶部撕口：一条不规则的锯齿线（绝对坐标）。"""
    r = random.Random(seed)
    pts = []
    x = float(PX0)
    while x < PX1:
        pts.append((x, PY0 + r.uniform(-amp, amp)))
        x += step * r.uniform(0.6, 1.4)
    pts.append((float(PX1), PY0 + r.uniform(-amp, amp)))
    return f"M{PX0},{PY0-70} " + " ".join("L%.1f,%.1f" % (px, py) for px, py in pts)


def page_path():
    """页面外形：四条边都带极轻的手工毛边。"""
    r = random.Random(11)
    d = f"M{PX0},{PY0} "
    x = float(PX0)
    while x < PX1:
        x += r.uniform(40, 90)
        d += "L%.1f,%.1f " % (min(x, PX1), PY0 + r.uniform(-3.5, 3.5))
    d += f"L{PX1},{PY0} "
    y = float(PY0)
    while y < PY1:
        y += r.uniform(40, 100)
        d += "L%.1f,%.1f " % (PX1 + r.uniform(-3.5, 3.5), min(y, PY1))
    d += f"L{PX1},{PY1} "
    x = float(PX1)
    while x > PX0:
        x -= r.uniform(40, 100)
        d += "L%.1f,%.1f " % (max(x, PX0), PY1 + r.uniform(-3.5, 3.5))
    d += f"L{PX0},{PY1} "
    y = float(PY1)
    while y > PY0:
        y -= r.uniform(40, 90)
        d += "L%.1f,%.1f " % (PX0 + r.uniform(-3.5, 3.5), max(y, PY0))
    return d + "Z"


def stroke_path():
    """底横「一」：枯笔。起笔重顿、中段饱满、收笔提锋。HYC 为笔的中心线。"""
    L = HX1 - HX0
    h = HTH / 2.0
    x0 = float(HX0)
    return (f"M{x0:.0f},{HYC+h*0.20:.0f} "
            f"C{x0-L*0.012:.0f},{HYC-h*0.92:.0f} {x0+L*0.030:.0f},{HYC-h*1.58:.0f} {x0+L*0.110:.0f},{HYC-h*1.62:.0f} "
            f"C{x0+L*0.300:.0f},{HYC-h*1.58:.0f} {x0+L*0.580:.0f},{HYC-h*1.22:.0f} {x0+L*0.820:.0f},{HYC-h*0.88:.0f} "
            f"L{HX1:.0f},{HYC-h*0.64:.0f} "
            f"L{HX1:.0f},{HYC+h*0.44:.0f} "
            f"C{x0+L*0.720:.0f},{HYC+h*1.06:.0f} {x0+L*0.380:.0f},{HYC+h*1.36:.0f} {x0+L*0.130:.0f},{HYC+h*1.46:.0f} "
            f"C{x0+L*0.050:.0f},{HYC+h*1.50:.0f} {x0+L*0.008:.0f},{HYC+h*1.02:.0f} {x0:.0f},{HYC+h*0.20:.0f} Z")


# ── 艺术体「元」：手写毛笔笔触（学参考图 1 的「福」：粗重、有斜势、飞白）──
def _bez(p0, p1, p2, p3, t):
    u = 1 - t
    return (u**3*p0[0] + 3*u*u*t*p1[0] + 3*u*t*t*p2[0] + t**3*p3[0],
            u**3*p0[1] + 3*u*u*t*p1[1] + 3*u*t*t*p2[1] + t**3*p3[1])


def _wcurve(stops):
    """分段插值的宽度曲线。第一段用线性（起笔出尖角），其余用 smoothstep（顿挫自然）。"""
    def f(t):
        for i in range(len(stops) - 1):
            t0, w0 = stops[i]
            t1, w1 = stops[i + 1]
            if t <= t1:
                u = (t - t0) / (t1 - t0) if t1 > t0 else 0.0
                if i > 0:
                    u = u * u * (3 - 2 * u)
                return w0 + (w1 - w0) * u
        return stops[-1][1]
    return f


def brush(p0, p1, p2, p3, wfn, n=64):
    """沿三次贝塞尔中心线生成变宽笔触的闭合轮廓。wfn(t) 返回该处全宽。"""
    L = []
    R = []
    for i in range(n + 1):
        t = i / n
        x, y = _bez(p0, p1, p2, p3, t)
        dt = 1e-3
        xa, ya = _bez(p0, p1, p2, p3, max(0.0, t - dt))
        xb, yb = _bez(p0, p1, p2, p3, min(1.0, t + dt))
        dx, dy = xb - xa, yb - ya
        ln = math.hypot(dx, dy) or 1.0
        nx, ny = -dy / ln, dx / ln
        w = wfn(t) / 2.0
        L.append((x + nx * w, y + ny * w))
        R.append((x - nx * w, y - ny * w))
    return ("M" + " L".join("%.1f,%.1f" % q for q in L) + " L"
            + " L".join("%.1f,%.1f" % q for q in reversed(R)) + " Z")


#   中心线四点（em 坐标，y 向下）              宽度曲线 (t, 宽/em)
STROKES = [
    # 第一横：短，向右上斜；起笔侧锋切入，中段提，末端回锋
    ((0.300, 0.330), (0.420, 0.305), (0.545, 0.283), (0.672, 0.258),
     [(0, 0.030), (0.045, 0.200), (0.115, 0.236), (0.26, 0.168), (0.60, 0.146),
      (0.84, 0.178), (0.95, 0.158), (1, 0.040)]),
    # 第二横：长而重，起笔更顿
    ((0.075, 0.545), (0.300, 0.512), (0.620, 0.476), (0.945, 0.432),
     [(0, 0.034), (0.045, 0.224), (0.110, 0.262), (0.26, 0.184), (0.58, 0.158),
      (0.84, 0.196), (0.95, 0.170), (1, 0.046)]),
    # 撇：起笔埋在第二横里，左下出锋
    ((0.462, 0.462), (0.418, 0.640), (0.296, 0.806), (0.108, 0.972),
     [(0, 0.100), (0.055, 0.214), (0.20, 0.196), (0.58, 0.136), (0.88, 0.064),
      (1, 0.012)]),
    # 竖弯钩：竖下再向右平弯（弯要收紧，不要成圈）
    ((0.628, 0.428), (0.606, 0.700), (0.668, 0.892), (0.876, 0.896),
     [(0, 0.080), (0.045, 0.202), (0.16, 0.180), (0.60, 0.164), (0.90, 0.172),
      (1, 0.128)]),
    # 钩：向上挑出锋
    ((0.848, 0.908), (0.912, 0.880), (0.948, 0.818), (0.962, 0.706),
     [(0, 0.128), (0.42, 0.092), (0.82, 0.044), (1, 0.008)]),
]


def yuan_paths(size, cx, cy):
    """毛笔「元」的全部笔触。cx/cy 为字形中心。返回 path 列表。"""
    # 笔画包围盒（em）：x 0.075..0.976，y 0.258..0.972
    x0 = cx - (0.075 + 0.976) / 2 * size
    y0 = cy - (0.258 + 0.972) / 2 * size
    out = []
    for (p0, p1, p2, p3, st) in STROKES:
        P = [(x0 + a[0] * size, y0 + a[1] * size) for a in (p0, p1, p2, p3)]
        out.append(brush(P[0], P[1], P[2], P[3], _wcurve([(t, w * size) for t, w in st])))
    return out


YUAN_SIZE = 900
YUAN_CX = (PX0 + PX1) / 2
YUAN_CY = (MID_Y + PY1) / 2 - 20
YUAN_PATHS = yuan_paths(YUAN_SIZE, YUAN_CX, YUAN_CY)
YUAN_D = " ".join(YUAN_PATHS)

DEFS = f'''<defs>
  <radialGradient id="bg" cx="50%" cy="38%" r="92%">
    <stop offset="0"   stop-color="#2B4E3E"/>
    <stop offset=".50" stop-color="{BG}"/>
    <stop offset="1"   stop-color="{BG_D}"/>
  </radialGradient>
  <radialGradient id="halo" cx="50%" cy="50%" r="50%">
    <stop offset="0"   stop-color="#E8D5A6" stop-opacity=".26"/>
    <stop offset=".55" stop-color="#C9A96B" stop-opacity=".08"/>
    <stop offset="1"   stop-color="#C9A96B" stop-opacity="0"/>
  </radialGradient>
  <linearGradient id="pageg" x1="0.1" y1="0" x2="0.4" y2="1">
    <stop offset="0"   stop-color="#FEFCF6"/>
    <stop offset=".55" stop-color="{PAGE}"/>
    <stop offset="1"   stop-color="#EFE7D6"/>
  </linearGradient>
  <!-- 墨色：起笔浓、收笔淡 -->
  <linearGradient id="ink" x1="0" y1="0" x2="1" y2="0">
    <stop offset="0"   stop-color="#0B0906"/>
    <stop offset=".5"  stop-color="#18130F"/>
    <stop offset="1"   stop-color="#2E2720"/>
  </linearGradient>
  <!-- 底横「一」：香槟金，起笔亮、收笔暗 -->
  <linearGradient id="gold" x1="0" y1="0" x2="1" y2="0">
    <stop offset="0"    stop-color="{GOLD_L}"/>
    <stop offset=".28"  stop-color="{GOLD}"/>
    <stop offset=".55"  stop-color="{GOLD_L}"/>
    <stop offset=".80"  stop-color="{GOLD}"/>
    <stop offset="1"    stop-color="#9C7F48"/>
  </linearGradient>
  <!-- 朱砂：左上有高光 -->
  <linearGradient id="cinnabar" x1="0.15" y1="0" x2="0.8" y2="1">
    <stop offset="0"   stop-color="#C4281A"/>
    <stop offset=".55" stop-color="#A81E16"/>
    <stop offset="1"   stop-color="#86140E"/>
  </linearGradient>
  <!-- 飞白遮罩：左端几乎无飞白，右端（收笔）飞白最重 -->
  <linearGradient id="fbGrad" x1="0" y1="0" x2="1" y2="0">
    <stop offset="0"    stop-color="{BG}" stop-opacity="0"/>
    <stop offset=".30"  stop-color="{BG}" stop-opacity=".22"/>
    <stop offset=".66"  stop-color="{BG}" stop-opacity=".9"/>
    <stop offset="1"    stop-color="{BG}" stop-opacity="1"/>
  </linearGradient>
  <filter id="sh" x="-30%" y="-30%" width="160%" height="160%">
    <feGaussianBlur stdDeviation="52"/>
  </filter>
  <filter id="bloom" x="-10%" y="-60%" width="120%" height="220%">
    <feGaussianBlur stdDeviation="26"/>
  </filter>
  {FEIBAI}
  <clipPath id="pclip"><path d="{page_path()}"/></clipPath>
  <clipPath id="sclip"><path d="{stroke_path()}"/></clipPath>
  <clipPath id="yclip"><path d="{YUAN_D}"/></clipPath>
  {g_defs}
  {vignette_defs("vig", cx="50%", cy="46%", r="86%", start=".56", color="#040B08", alpha=".40")}
</defs>'''


def rays(cx, cy, n=120, r0=560, r1=2700):
    """背景放射线：参考图 1 的手法，从主体中心向外发散，细而密。"""
    out = []
    for i in range(n):
        a = math.pi * 2 * i / n + (0.006 if i % 2 else 0.0)
        k = 1.0 if i % 3 else 0.72          # 长短交错，打破规律感
        x0, y0 = cx + math.cos(a) * r0, cy + math.sin(a) * r0
        x1, y1 = cx + math.cos(a) * r0 * k + math.cos(a) * (r1 - r0) * k, \
                 cy + math.sin(a) * r0 * k + math.sin(a) * (r1 - r0) * k
        out.append(f'M{x0:.0f},{y0:.0f} L{x1:.0f},{y1:.0f}')
    return " ".join(out)


def plum_blossom(x, y, s, rot=0.0, fill=RED, core=None, opacity=None):
    """五瓣梅花：五片圆瓣绕中心 + 花蕊。"""
    o = f' opacity="{opacity}"' if opacity is not None else ""
    g = [f'<g transform="translate({x:.0f},{y:.0f}) rotate({rot:.0f})"{o}>']
    for i in range(5):
        a = math.radians(72 * i - 90)
        px, py = math.cos(a) * s * 0.62, math.sin(a) * s * 0.62
        g.append(f'<circle cx="{px:.1f}" cy="{py:.1f}" r="{s*0.50:.1f}" fill="{fill}"/>')
    g.append(f'<circle cx="0" cy="0" r="{s*0.36:.1f}" fill="{fill}"/>')
    c = core or "#F0D28C"
    g.append(f'<circle cx="0" cy="0" r="{s*0.17:.1f}" fill="{c}"/>')
    for i in range(5):
        a = math.radians(72 * i - 54)
        g.append(f'<circle cx="{math.cos(a)*s*0.30:.1f}" cy="{math.sin(a)*s*0.30:.1f}" r="{s*0.05:.1f}" fill="{c}"/>')
    g.append('</g>')
    return "".join(g)


def blossoms():
    """红梅：右上角一枝斜入，花开数朵；另有几片落瓣。参考图 4 的红梅意象。"""
    r = random.Random(17)
    out = []
    # 枝干：暗金褐，在墨绿底上隐约可见
    BR = "#4A3A28"
    out.append(f'<g stroke="{BR}" fill="none" stroke-linecap="round" opacity=".95">')
    out.append('<path d="M2060,60 C1900,150 1740,210 1560,300" stroke-width="13"/>')
    out.append('<path d="M1840,185 C1790,250 1730,300 1660,330" stroke-width="8"/>')
    out.append('<path d="M1690,250 C1640,280 1590,340 1560,420" stroke-width="7"/>')
    out.append('<path d="M1960,120 C1930,200 1900,250 1850,290" stroke-width="6"/>')
    out.append('</g>')
    # 花
    for (x, y, s) in [(1610, 262, 50), (1668, 336, 40), (1578, 430, 34), (1846, 292, 38),
                      (1742, 212, 30), (1940, 128, 44), (1452, 232, 26)]:
        out.append(plum_blossom(x, y, s, rot=r.uniform(0, 72), opacity=r.uniform(0.88, 1.0)))
    # 花苞
    for (x, y, s) in [(1610, 356, 15), (1900, 244, 13), (1486, 322, 12)]:
        out.append(f'<circle cx="{x}" cy="{y}" r="{s}" fill="{RED}" opacity=".9"/>')
    # 落瓣：少量、大一点、有方向
    for (x, y, s, rot) in [(1372, 478, 30, 28), (1720, 470, 24, -40), (1822, 610, 20, 62),
                           (332, 640, 26, 18), (238, 1180, 20, -24)]:
        d = (f"M0,{-s:.1f} C{s*0.85:.1f},{-s*0.55:.1f} {s*0.80:.1f},{s*0.50:.1f} 0,{s:.1f} "
             f"C{-s*0.80:.1f},{s*0.50:.1f} {-s*0.85:.1f},{-s*0.55:.1f} 0,{-s:.1f} Z")
        out.append(f'<path d="{d}" fill="{RED}" opacity=".86" transform="translate({x},{y}) rotate({rot})"/>')
    return "".join(out)


def body(anim=False):
    a = ' class="a"' if anim else ""
    p = []
    p.append(f'<rect width="{W}" height="{H}" fill="url(#bg)"/>')
    # 主体背后的暖光晕 + 放射线（参考图 1）
    p.append(f'<ellipse cx="{(PX0+PX1)/2}" cy="{(PY0+PY1)/2}" rx="1250" ry="1450" fill="url(#halo)"/>')
    p.append(f'<path id="rays"{a} d="{rays((PX0+PX1)/2, (PY0+PY1)/2)}" stroke="{GOLD_L}" stroke-width="1.3" opacity=".07" fill="none"/>')

    # ── 日历页 = 「日」──
    p.append(f'<rect x="{PX0+34}" y="{PY0+60}" width="{PW}" height="{PH}" fill="#040C08" opacity=".55" filter="url(#sh)"/>')
    p.append(f'<path d="{page_path()}" fill="url(#pageg)"/>')

    inner = []
    # 装订带
    inner.append(f'<rect x="{PX0}" y="{PY0}" width="{PW}" height="{MID_Y-PY0}" fill="{PAGE_D}" opacity=".85"/>')
    # 「日」的中横
    inner.append(f'<rect x="{PX0}" y="{MID_Y-7}" width="{PW}" height="14" fill="{INK}"/>')
    # 装订孔
    for bx in (PX0 + PW * 0.28, PX0 + PW * 0.72):
        inner.append(f'<circle cx="{bx:.0f}" cy="{PY0+138}" r="26" fill="{BG}"/>')
        inner.append(f'<circle cx="{bx:.0f}" cy="{PY0+138}" r="26" fill="none" stroke="{INK}" stroke-width="1.6" opacity=".30"/>')
    # 页眉：年份
    inner.append(f'<text x="{YUAN_CX}" y="{PY0+322}" text-anchor="middle" font-family="{SERIF_EN}" font-size="96" '
                 f'letter-spacing="30" fill="{INK}" opacity=".88">2027</text>')
    inner.append(f'<text x="{YUAN_CX}" y="{PY0+392}" text-anchor="middle" font-family="{SERIF_CN}" font-size="29" '
                 f'letter-spacing="18" fill="{INK}" opacity=".58">一月一日</text>')

    # ── 艺术体「元」：手写毛笔 + 沿笔画走向的斜飞白（学参考图 1）──
    inner.append(f'<g id="yuan"{a} transform="rotate(-5 {YUAN_CX} {YUAN_CY}) skewX(-5)">')
    inner.append(f'<path d="{YUAN_D}" fill="{INK}" opacity=".13" transform="translate(13,9)"/>')
    inner.append(f'<path d="{YUAN_D}" fill="url(#cinnabar)"/>')
    # 飞白：裁在字形里，纸色矩形旋转 -26°，丝缕就沿撇的走向走
    inner.append('<g clip-path="url(#yclip)">')
    inner.append(f'<rect x="{YUAN_CX-900}" y="{YUAN_CY-900}" width="1800" height="1800" fill="{PAGE}" '
                 f'filter="url(#stone)" opacity=".17" transform="rotate(-26 {YUAN_CX} {YUAN_CY})"/>')
    inner.append(f'<rect x="{YUAN_CX-900}" y="{YUAN_CY-900}" width="1800" height="1800" fill="{PAGE}" '
                 f'filter="url(#stone2)" opacity=".10" transform="rotate(-26 {YUAN_CX} {YUAN_CY})"/>')
    inner.append('</g>')
    inner.append('</g>')

    # 页面底部：极小的历法小字
    inner.append(f'<text x="{YUAN_CX}" y="{PY1-70}" text-anchor="middle" font-family="{SERIF_CN}" font-size="27" '
                 f'letter-spacing="12" fill="{INK}" opacity=".60">星期五 · 丙午年十一月廿四</text>')
    # 纸面喷溅
    inner.append(f'<rect x="{PX0}" y="{PY0}" width="{PW}" height="{PH}" filter="url(#speck)" opacity=".30"/>')

    p.append('<g clip-path="url(#pclip)">' + "\n".join(inner) + '</g>')

    # 撕口
    p.append(f'<path d="{tear_edge()}" fill="url(#bg)"/>')
    p.append(f'<path d="{tear_edge()}" fill="none" stroke="#0A1712" stroke-width="2.4" opacity=".55" transform="translate(0,4)"/>')

    # ── 底横 = 「旦」的「一」：香槟金枯笔飞白 ──
    p.append(f'<path d="{stroke_path()}" fill="{GOLD}" opacity=".16" filter="url(#bloom)"/>')
    p.append(f'<g id="heng"{a}>')
    p.append(f'<path d="{stroke_path()}" fill="url(#gold)"/>')
    p.append('<g clip-path="url(#sclip)">')
    p.append(f'<rect x="{HX0-40}" y="{HYC-190}" width="{HX1-HX0+80}" height="380" fill="url(#fbGrad)" filter="url(#feibai)"/>')
    p.append(f'<rect x="{HX0-40}" y="{HYC-190}" width="{HX1-HX0+80}" height="380" fill="url(#fbGrad)" filter="url(#feibai2)" opacity=".7"/>')
    p.append('</g></g>')

    # ── 红梅：右上角一枝斜入 ──
    p.append(f'<g id="petals"{a}>{blossoms()}</g>')

    # ── 底横之下：英文大标题 + 日期 + 朱文小印 ──
    p.append(f'<g id="date"{a} fill="{CREAM}">')
    p.append(f'<text x="{HX0+8}" y="{HYC+196}" font-family="{SERIF_EN}" font-size="84" letter-spacing="10" opacity=".94">2027.01.01</text>')
    p.append(f'<text x="{HX0+8}" y="{HYC+262}" font-family="{SANS_EN}" font-size="27" letter-spacing="15" fill="{GOLD_L}" opacity=".85">NEW YEAR&#8217;S DAY</text>')
    p.append('</g>')

    p.append(f'''<g id="seal"{a} transform="translate({HX1-50},{HYC+196})">
      <rect x="-44" y="-44" width="88" height="88" rx="5" fill="{RED}"/>
      <text x="0" y="-5" text-anchor="middle" font-family="{KAI}" font-size="36" fill="{PAGE}">丙</text>
      <text x="0" y="35" text-anchor="middle" font-family="{KAI}" font-size="36" fill="{PAGE}">午</text>
    </g>''')

    # ── 海报级小字 ──
    p.append(f'<g id="top"{a} fill="{CREAM}">')
    p.append(f'<text x="150" y="190" font-family="{SANS_EN}" font-size="25" letter-spacing="11" opacity=".62">01 / 01 / 2027</text>')
    p.append(f'<text x="{W-150}" y="190" text-anchor="end" font-family="{SERIF_EN}" font-style="italic" '
             f'font-size="34" opacity=".62">the first page</text>')
    p.append('</g>')

    p.append(f'<g id="foot"{a} fill="{CREAM}">')
    p.append(f'<text x="150" y="{H-140}" font-family="{SERIF_CN}" font-size="27" letter-spacing="9" opacity=".62">二〇二七年 · 元旦</text>')
    p.append(f'<text x="{W-150}" y="{H-140}" text-anchor="end" font-family="{SANS_EN}" font-size="25" '
             f'letter-spacing="11" opacity=".62">FRIDAY</text>')
    p.append('</g>')

    p.append(f'<rect width="{W}" height="{H}" fill="url(#{g_id})" opacity=".55" style="mix-blend-mode:multiply"/>')
    p.append(f'<rect width="{W}" height="{H}" fill="url(#vig)"/>')
    return "\n".join(p)


def build_svg():
    return (f'<?xml version="1.0" encoding="UTF-8"?>\n'
            f'<svg xmlns="http://www.w3.org/2000/svg" width="20cm" height="30cm" '
            f'viewBox="0 0 {W} {H}">\n{DEFS}\n{body(False)}\n</svg>\n')


ANIM = '''
  tl.from('#poster #rays',  {opacity:0, scale:.6, transformOrigin:'50% 40%', duration:2.2, ease:'power2.out'})
    .from('#poster #yuan',  {opacity:0, scale:.86, transformOrigin:'50% 50%', duration:1.6, ease:'power4.out'}, '-=1.4')
    .from('#poster #heng',  {scaleX:0, transformOrigin:'0% 50%', duration:2.0, ease:'power2.inOut'}, '-=0.9')
    .from('#poster #petals',{opacity:0, y:-60, duration:2.0, ease:'power1.out'}, '-=1.6')
    .from('#poster #seal',  {opacity:0, scale:.6, duration:.8}, '-=0.7')
    .from('#poster #date',  {opacity:0, y:18, duration:1.1}, '-=0.8')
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
        html_shell(inner, "元旦 2027 · 元旦二字", "B12 元旦二字 · 20×30cm · 300dpi · RGB", extra_js=ANIM))
    open(os.path.join(out, "html", "_r_" + NAME + ".html"), "w", encoding="utf-8").write(render_html(s, BG))
    print("built", NAME)


if __name__ == "__main__":
    build()
