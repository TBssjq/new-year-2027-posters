# -*- coding: utf-8 -*-
"""B05 · 远山晨雾 —— 五层山脊，天光自山后透出。

着色器噪波做不出山的骨法（试了 fbm 圆丘、ridged noise 两版，都像云雾），
这里改用 SVG：1D ridged noise（1-|sin| 叠加）天然是「尖峰 + 圆谷」，
再叠一层低频包络控制大起伏，采样成折线，层层压下去。

配色走降饱和：夜蓝 → 暮紫 → 陶粉 → 晨金，山由浅入深，层间起雾。
朱砂小日半掩在远山后。文字只留三处：竖排「元旦」、一行日期、一行英文。
"""
import os
import sys
import math
import random

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from lib.kit import *
from lib.glyph import glyph, text_d

NAME = "B05_远山晨雾"

CREAM = "#F2E9DA"
SUN = "#C9482E"
SUN_L = "#E8704A"

# ── 山脊：1D ridged noise ───────────────────────────────
def ridged(x, seed, octaves=6, sharp=1.5):
    """尖峰圆谷。x 为归一化横坐标 * 频率。返回 0..1。"""
    r = random.Random(seed)
    v = 0.0
    amp = 1.0
    f = 1.0
    tot = 0.0
    for _ in range(octaves):
        ph = r.uniform(0, math.pi * 2)
        n = 1.0 - abs(math.sin(x * f * math.pi + ph))
        v += (n ** sharp) * amp
        tot += amp
        amp *= 0.5
        f *= 2.07
    return v / tot


def _tri(x, cx, w, p=1.25):
    """尖峰：三角核，p 越大越尖。"""
    k = 1.0 - abs(x - cx) / w
    return (k ** p) if k > 0 else 0.0


def layer_pts(seed, base, amp, freq, drift=0.0, peaks=(), step=6):
    """一层山的折线点。base 为谷底基线，amp 为噪波起伏，peaks 为 [(x, 高, 半宽)] 主峰。"""
    pts = []
    x = -30.0
    while x <= W + 30:
        t = x / W
        env = 0.55 + 0.45 * math.sin(t * math.pi * 1.15 + seed * 0.7)
        y = base - amp * (0.55 * ridged(t * freq + drift, seed) + 0.25 * env)
        for (px, ph, pw) in peaks:
            y -= ph * _tri(x, px, pw)
        pts.append((x, y))
        x += step
    return pts


def layer_path(pts):
    """折线点 → 闭合路径（向下封底）。"""
    d = "M" + " L".join("%.1f,%.1f" % (px, py) for px, py in pts)
    d += " L%d,%d L-30,%d Z" % (W + 30, H + 30, H + 30)
    return d


def y_at(pts, x):
    """取折线在横坐标 x 处的 y（线性插值）。"""
    for i in range(len(pts) - 1):
        x0, y0 = pts[i]
        x1, y1 = pts[i + 1]
        if x0 <= x <= x1:
            return y0 + (y1 - y0) * (x - x0) / (x1 - x0)
    return pts[-1][1]


#        seed  base   amp  freq  drift  主峰 [(x, 高, 半宽)]
LAYERS = [
    (11, 1600, 210, 2.1, 0.00, [(1370, 340, 640)]),
    (23, 1830, 230, 1.8, 0.37, [(540, 360, 600)]),
    (37, 2080, 250, 1.5, 0.71, [(1520, 340, 660)]),
    (51, 2340, 270, 1.3, 0.19, [(360, 310, 560)]),
    (67, 2610, 280, 1.1, 0.53, [(1280, 270, 720)]),
]

#        峰色       谷色（融进雾里）
M_COL = [
    ("#A49CBE", "#E8D2BE"),
    ("#7B749B", "#CDB6AF"),
    ("#544E73", "#978492"),
    ("#302B4A", "#5E5272"),
    ("#1B1829", "#2B2540"),
]

SKY = [("0", "#0C152E"), (".20", "#232849"), (".40", "#5A5076"),
       (".56", "#A3767A"), (".70", "#DFA377"), (".85", "#F4D09A"),
       ("1", "#FBE6BC")]

SKY_DEFS = "".join(
    '<stop offset="%s" stop-color="%s"/>' % (o, c) for o, c in SKY)

MG_DEFS = "".join(
    '<linearGradient id="mg%d" gradientUnits="userSpaceOnUse" x1="0" y1="%d" x2="0" y2="%d">'
    '<stop offset="0" stop-color="%s"/><stop offset="1" stop-color="%s"/></linearGradient>'
    % (i + 1, b - a - 340, b + 260, M_COL[i][0], M_COL[i][1])
    for i, (s, b, a, f, dr, pk) in enumerate(LAYERS))

g_defs, g_id = grain_defs(seed=1505, tint=(0.34, 0.29, 0.22), strength=0.9, bias=-0.30)

DEFS = f'''<defs>
  <linearGradient id="sky" gradientUnits="userSpaceOnUse" x1="0" y1="0" x2="0" y2="1580">
    {SKY_DEFS}
  </linearGradient>
  <radialGradient id="glow" cx="50%" cy="50%" r="50%">
    <stop offset="0"   stop-color="#FFF0CC" stop-opacity=".95"/>
    <stop offset=".35" stop-color="#F8D49A" stop-opacity=".55"/>
    <stop offset="1"   stop-color="#F0B880" stop-opacity="0"/>
  </radialGradient>
  <radialGradient id="sunfill" cx="42%" cy="38%" r="70%">
    <stop offset="0"   stop-color="{SUN_L}"/>
    <stop offset="1"   stop-color="{SUN}"/>
  </radialGradient>
  {MG_DEFS}
  <filter id="mist" x="-40%" y="-300%" width="180%" height="700%">
    <feGaussianBlur stdDeviation="58"/>
  </filter>
  {g_defs}
  {vignette_defs("vig", cx="50%", cy="42%", r="86%", start=".62", color="#050814", alpha=".30")}
</defs>'''


def body(anim=False):
    a = ' class="a"' if anim else ""
    p = []
    p.append(f'<rect width="{W}" height="{H}" fill="url(#sky)"/>')

    all_pts = [layer_pts(s, b, am, f, dr, pk) for (s, b, am, f, dr, pk) in LAYERS]

    # ── 晨光 + 朱砂日（半掩在远山脊线后）──
    SUN_X = 1700
    sun_cy = y_at(all_pts[0], SUN_X) - 26
    p.append(f'<ellipse id="glow"{a} cx="{SUN_X-120}" cy="{sun_cy+60}" rx="900" ry="400" fill="url(#glow)"/>')
    p.append(f'<circle id="sun"{a} cx="{SUN_X}" cy="{sun_cy:.0f}" r="76" fill="url(#sunfill)"/>')

    # ── 五层山 + 层间雾 ──
    for i, pts in enumerate(all_pts):
        p.append(f'<path id="m{i+1}"{a} d="{layer_path(pts)}" fill="url(#mg{i+1})"/>')
        if i < len(all_pts) - 1:
            base = LAYERS[i][1]
            p.append(f'<ellipse id="fog{i+1}"{a} cx="1000" cy="{base+40}" rx="1400" ry="74" '
                     f'fill="#F8E2C4" opacity="{0.26 - i*0.045:.2f}" filter="url(#mist)"/>')

    # ── 文字 ──
    p.append(f'<g id="top"{a}>')
    p.append(f'<text x="170" y="205" font-family="{SANS_EN}" font-size="25" letter-spacing="11" '
             f'fill="{CREAM}" opacity=".72">2027 · 01 · 01</text>')
    p.append(f'<path d="M170,236 H520" stroke="{CREAM}" stroke-width="1.6" opacity=".45"/>')
    p.append('</g>')

    p.append(f'<g id="title"{a}>')
    p.append(vtext_path(318, 348, "元旦", 250, CREAM, key="serif-heavy", gap=1.10))
    p.append('</g>')

    p.append(f'<g id="sub"{a}>')
    p.append(f'<path d="M452,372 V1010" stroke="{CREAM}" stroke-width="1.4" opacity=".40"/>')
    p.append(vtext(508, 400, "新岁启封万象更新", 37, CREAM, SERIF_CN, 400, gap=1.62, opacity=".80"))
    p.append('</g>')

    p.append(f'<g id="foot"{a}>')
    p.append(f'<text x="170" y="2846" font-family="{SERIF_EN}" font-style="italic" font-size="52" '
             f'fill="{CREAM}" opacity=".92">New Year&#8217;s Day</text>')
    p.append(f'<text x="170" y="2908" font-family="{SERIF_CN}" font-size="30" letter-spacing="7" '
             f'fill="{CREAM}" opacity=".78">丙午年十一月廿四 · 冬至后第十一日</text>')
    p.append(f'<text x="{W-170}" y="2906" text-anchor="end" font-family="{SERIF_EN}" font-size="112" '
             f'fill="{CREAM}" opacity=".94" letter-spacing="4">2027</text>')
    p.append('</g>')

    p.append(f'<rect width="{W}" height="{H}" fill="url(#{g_id})" opacity=".50" style="mix-blend-mode:multiply"/>')
    p.append(f'<rect width="{W}" height="{H}" fill="url(#vig)"/>')
    return "\n".join(p)


def build_svg():
    return (f'<?xml version="1.0" encoding="UTF-8"?>\n'
            f'<svg xmlns="http://www.w3.org/2000/svg" width="20cm" height="30cm" '
            f'viewBox="0 0 {W} {H}">\n{DEFS}\n{body(False)}\n</svg>\n')


ANIM = '''
  tl.from('#poster #glow', {opacity:0, scale:.72, transformOrigin:'50% 50%', duration:2.0, ease:'power2.out'})
    .from('#poster #sun',  {opacity:0, y:70, duration:1.8, ease:'power3.out'}, '-=1.6')
    .from('#poster #m5',   {opacity:0, y:120, duration:1.3, ease:'power3.out'}, '-=1.4')
    .from('#poster #fog4', {opacity:0, duration:1.6}, '-=1.1')
    .from('#poster #m4',   {opacity:0, y:110, duration:1.3, ease:'power3.out'}, '-=1.3')
    .from('#poster #fog3', {opacity:0, duration:1.6}, '-=1.1')
    .from('#poster #m3',   {opacity:0, y:100, duration:1.3, ease:'power3.out'}, '-=1.3')
    .from('#poster #fog2', {opacity:0, duration:1.6}, '-=1.1')
    .from('#poster #m2',   {opacity:0, y:90, duration:1.3, ease:'power3.out'}, '-=1.3')
    .from('#poster #fog1', {opacity:0, duration:1.6}, '-=1.1')
    .from('#poster #m1',   {opacity:0, y:80, duration:1.4, ease:'power3.out'}, '-=1.3')
    .from('#poster #title',{opacity:0, y:40, duration:1.4, ease:'power4.out'}, '-=0.9')
    .from('#poster #sub',  {opacity:0, y:30, duration:1.2}, '-=1.0')
    .from('#poster #top',  {opacity:0, y:-16, duration:1.0}, '-=1.1')
    .from('#poster #foot', {opacity:0, y:26, duration:1.2}, '-=1.0');
'''


def build():
    here = os.path.dirname(os.path.abspath(__file__))
    out = os.path.join(os.path.dirname(here), "out")
    s = build_svg()
    open(os.path.join(out, "svg", NAME + ".svg"), "w", encoding="utf-8").write(s)
    inner = s.split("?>", 1)[1].replace('width="20cm" height="30cm"', "")
    open(os.path.join(out, "html", NAME + ".html"), "w", encoding="utf-8").write(
        html_shell(inner, "元旦 2027 · 远山晨雾", "B05 远山晨雾 · 20×30cm · 300dpi · RGB", extra_js=ANIM))
    open(os.path.join(out, "html", "_r_" + NAME + ".html"), "w", encoding="utf-8").write(render_html(s, "#0C152E"))
    print("built", NAME)


if __name__ == "__main__":
    build()
