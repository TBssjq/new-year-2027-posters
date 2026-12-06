# -*- coding: utf-8 -*-
"""B10 · 归雁 —— 一队雁排成人字，从晨空里斜过。

主体是雁阵：十几只剪影，近大远小，翅膀角度各不相同，排成一道斜向的人字。
天空是从陶粉到晨金的大渐变，底部压一层极淡的远山。

雁的画法：两片翅膀各一条二次曲线，中间一个梭形身。全部用同一个函数生成，
只改大小、旋转和展翅相位——保证「是同一群鸟」而不是散点。
"""
import os
import sys
import math
import random

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from lib.kit import *
from lib.glyph import glyph, text_d

NAME = "B10_归雁"

INK = "#1C1A22"
CREAM = "#F4ECDD"
RED = "#C0422C"

g_defs, g_id = grain_defs(seed=2010, tint=(0.32, 0.28, 0.22), strength=0.9, bias=-0.30)


def goose(x, y, s, flap=0.0, rot=0.0, fill=INK, opacity=None):
    """一只雁的剪影。s 为体长；flap ∈ [-1,1] 控制翅膀上扬/下压；rot 为朝向角度（度）。"""
    w = s * 0.62                      # 翼展半宽
    lift = flap * s * 0.36            # 翅尖相对身体的上下位移
    body = s * 0.50
    d = (f"M{-body*0.55:.1f},{s*0.04:.1f} "
         f"Q0,{-s*0.10:.1f} {body*0.62:.1f},{s*0.02:.1f} "
         f"Q0,{s*0.13:.1f} {-body*0.55:.1f},{s*0.04:.1f} Z "
         f"M{-body*0.10:.1f},{-s*0.01:.1f} "
         f"Q{-w*0.45:.1f},{-s*0.20 - lift*0.55:.1f} {-w:.1f},{-lift:.1f} "
         f"Q{-w*0.50:.1f},{-s*0.06 - lift*0.30:.1f} {-body*0.30:.1f},{s*0.02:.1f} Z "
         f"M{body*0.08:.1f},{-s*0.01:.1f} "
         f"Q{w*0.45:.1f},{-s*0.20 - lift*0.55:.1f} {w:.1f},{-lift:.1f} "
         f"Q{w*0.50:.1f},{-s*0.06 - lift*0.30:.1f} {body*0.30:.1f},{s*0.02:.1f} Z")
    o = f' opacity="{opacity}"' if opacity is not None else ""
    return f'<path d="{d}" fill="{fill}"{o} transform="translate({x:.1f},{y:.1f}) rotate({rot:.1f})"/>'


def ridge(seed, base, amp, n=7):
    r = random.Random(seed)
    pts = [(-40.0, base), (float(W) + 40, base)]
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
    return "M" + " L".join("%.1f,%.1f" % q for q in pts) + f" L{W+40},{H} L-40,{H} Z"


def flock():
    """人字形雁阵。领头一只在最前，两翼向后斜下展开，近大远小。"""
    r = random.Random(1010)
    out = []
    S = 165.0
    lead = (1250.0, 470.0)
    out.append((lead[0], lead[1], S, r.uniform(-0.25, 0.25), -14))
    #        方向 x   方向 y  旋转
    for (dx, dy, rot) in ((-0.82, 0.58, -22), (0.86, 0.74, -6)):
        for k in range(1, 5):
            x = lead[0] + dx * S * 1.25 * k * (1.0 - 0.04 * k)
            y = lead[1] + dy * S * k * (1.0 + 0.03 * k)
            x += r.uniform(-10, 10)
            y += r.uniform(-9, 9)
            s = S * (1.0 - 0.07 * k) * r.uniform(0.95, 1.05)
            out.append((x, y, s, r.uniform(-0.85, 0.85), rot + r.uniform(-6, 6)))
    return out


DEFS = f'''<defs>
  <linearGradient id="sky" x1="0" y1="0" x2="0" y2="1">
    <stop offset="0"    stop-color="#2B3352"/>
    <stop offset=".22"  stop-color="#5B5478"/>
    <stop offset=".44"  stop-color="#A8787C"/>
    <stop offset=".62"  stop-color="#DD9E78"/>
    <stop offset=".78"  stop-color="#F0C58C"/>
    <stop offset="1"    stop-color="#F8E2B8"/>
  </linearGradient>
  <radialGradient id="sun" cx="50%" cy="50%" r="50%">
    <stop offset="0"   stop-color="#FFF4D8" stop-opacity=".95"/>
    <stop offset=".30" stop-color="#FBDCA6" stop-opacity=".55"/>
    <stop offset="1"   stop-color="#F2B880" stop-opacity="0"/>
  </radialGradient>
  <linearGradient id="h1" x1="0" y1="0" x2="0" y2="1">
    <stop offset="0" stop-color="#C49C96"/>
    <stop offset="1" stop-color="#EBC9A6"/>
  </linearGradient>
  <linearGradient id="h2" x1="0" y1="0" x2="0" y2="1">
    <stop offset="0" stop-color="#8C7284"/>
    <stop offset="1" stop-color="#C9A296"/>
  </linearGradient>
  <linearGradient id="h3" x1="0" y1="0" x2="0" y2="1">
    <stop offset="0" stop-color="#4A3F58"/>
    <stop offset="1" stop-color="#7E687A"/>
  </linearGradient>
  <filter id="mist" x="-40%" y="-300%" width="180%" height="700%">
    <feGaussianBlur stdDeviation="52"/>
  </filter>
  {g_defs}
  {vignette_defs("vig", cx="50%", cy="46%", r="86%", start=".60", color="#1A1420", alpha=".26")}
</defs>'''


def body(anim=False):
    a = ' class="a"' if anim else ""
    p = []
    p.append(f'<rect width="{W}" height="{H}" fill="url(#sky)"/>')

    # ── 天光与初日（半掩在远山后）──
    p.append(f'<ellipse id="glow"{a} cx="560" cy="2230" rx="980" ry="560" fill="url(#sun)"/>')
    p.append(f'<circle id="sun"{a} cx="560" cy="2200" r="78" fill="#FFE4B4"/>')
    p.append(f'<circle id="sun2"{a} cx="560" cy="2200" r="52" fill="#FFF6DE" opacity=".9"/>')

    # ── 远山三层 + 雾 ──
    p.append(f'<path id="m1"{a} d="{ridge(7, 2380, 150)}" fill="url(#h1)"/>')
    p.append(f'<ellipse id="f1"{a} cx="1000" cy="2500" rx="1500" ry="80" fill="#FBE6C4" opacity=".34" filter="url(#mist)"/>')
    p.append(f'<path id="m2"{a} d="{ridge(19, 2600, 170)}" fill="url(#h2)"/>')
    p.append(f'<ellipse id="f2"{a} cx="1000" cy="2730" rx="1500" ry="72" fill="#F8DCB8" opacity=".26" filter="url(#mist)"/>')
    p.append(f'<path id="m3"{a} d="{ridge(31, 2840, 150)}" fill="url(#h3)"/>')

    # ── 雁阵 ──
    p.append(f'<g id="flock"{a}>')
    for (x, y, s, fl, rot) in flock():
        p.append(goose(x, y, s, flap=fl, rot=rot))
    p.append('</g>')

    # ── 文字 ──
    p.append(f'<g id="title"{a}>')
    p.append(vtext_path(320, 520, "元旦", 240, CREAM, key="serif-heavy", gap=1.12, opacity=".96"))
    p.append('</g>')
    p.append(f'<g id="sub"{a} fill="{CREAM}">')
    p.append(f'<path d="M456,546 V1100" stroke="{CREAM}" stroke-width="1.4" opacity=".40"/>')
    p.append(vtext(512, 572, "新岁启封万象更新", 36, CREAM, SERIF_CN, 400, gap=1.60, opacity=".80"))
    p.append('</g>')

    p.append(f'<g id="top"{a} fill="{CREAM}">')
    p.append(f'<text x="150" y="190" font-family="{SANS_EN}" font-size="25" letter-spacing="11" opacity=".72">2027 · 01 · 01</text>')
    p.append(f'<text x="{W-150}" y="190" text-anchor="end" font-family="{SERIF_EN}" font-style="italic" '
             f'font-size="32" opacity=".72">the first flight</text>')
    p.append('</g>')

    p.append(f'<g id="foot"{a} fill="{CREAM}">')
    p.append(f'<text x="150" y="{H-130}" font-family="{SERIF_EN}" font-style="italic" font-size="50" opacity=".92">New Year&#8217;s Day</text>')
    p.append(f'<text x="{W-150}" y="{H-130}" text-anchor="end" font-family="{SERIF_CN}" font-size="28" '
             f'letter-spacing="9" opacity=".72">丙午年十一月廿四 · 冬至后第十一日</text>')
    p.append('</g>')

    p.append(f'<rect width="{W}" height="{H}" fill="url(#{g_id})" opacity=".52" style="mix-blend-mode:multiply"/>')
    p.append(f'<rect width="{W}" height="{H}" fill="url(#vig)"/>')
    return "\n".join(p)


def build_svg():
    return (f'<?xml version="1.0" encoding="UTF-8"?>\n'
            f'<svg xmlns="http://www.w3.org/2000/svg" width="20cm" height="30cm" '
            f'viewBox="0 0 {W} {H}">\n{DEFS}\n{body(False)}\n</svg>\n')


ANIM = '''
  tl.from('#poster #glow',  {opacity:0, scale:.7, transformOrigin:'50% 50%', duration:2.0, ease:'power2.out'})
    .from('#poster #sun',   {opacity:0, y:60, duration:1.8, ease:'power3.out'}, '-=1.6')
    .from('#poster #m1',    {opacity:0, y:70, duration:1.4, ease:'power3.out'}, '-=1.5')
    .from('#poster #f1',    {opacity:0, duration:1.6}, '-=1.1')
    .from('#poster #m2',    {opacity:0, y:70, duration:1.4, ease:'power3.out'}, '-=1.3')
    .from('#poster #f2',    {opacity:0, duration:1.6}, '-=1.1')
    .from('#poster #m3',    {opacity:0, y:70, duration:1.4, ease:'power3.out'}, '-=1.3')
    .from('#poster #flock', {opacity:0, x:-140, y:-70, duration:2.4, ease:'power2.out'}, '-=2.0')
    .from('#poster #title', {opacity:0, y:36, duration:1.4, ease:'power4.out'}, '-=1.2')
    .from('#poster #sub',   {opacity:0, y:26, duration:1.2}, '-=1.0')
    .from('#poster #top',   {opacity:0, y:-16, duration:1.0}, '-=1.0')
    .from('#poster #foot',  {opacity:0, y:22, duration:1.0}, '-=0.9');
'''


def build():
    here = os.path.dirname(os.path.abspath(__file__))
    out = os.path.join(os.path.dirname(here), "out")
    s = build_svg()
    open(os.path.join(out, "svg", NAME + ".svg"), "w", encoding="utf-8").write(s)
    inner = s.split("?>", 1)[1].replace('width="20cm" height="30cm"', "")
    open(os.path.join(out, "html", NAME + ".html"), "w", encoding="utf-8").write(
        html_shell(inner, "元旦 2027 · 归雁", "B10 归雁 · 20×30cm · 300dpi · RGB", extra_js=ANIM))
    open(os.path.join(out, "html", "_r_" + NAME + ".html"), "w", encoding="utf-8").write(render_html(s, "#2B3352"))
    print("built", NAME)


if __name__ == "__main__":
    build()
