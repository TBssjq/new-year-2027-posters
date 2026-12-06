# -*- coding: utf-8 -*-
"""海报公共工具层：纹理、竖排文字、裁切线、配色。"""
import math

W, H = 2000, 3000          # viewBox，对应 20x30cm


# ── 配色 ────────────────────────────────────────────────
class P:
    # 朱红系
    RED     = "#C2351D"
    RED_D   = "#8A1C11"
    RED_L   = "#E8633A"
    RED_XL  = "#F27A4A"
    # 墨
    INK     = "#16130F"
    INK_S   = "#3A342B"
    # 纸
    PAPER   = "#EFE6D5"
    PAPER_D = "#D9CFBB"
    PAPER_L = "#F7F1E4"
    # 金
    GOLD    = "#AE8739"
    GOLD_L  = "#D9B45F"
    GOLD_XL = "#F0D28C"
    # 灰
    GREY    = "#7A7165"
    GREY_L  = "#A39A8C"
    # 绿
    GREEN   = "#3E7A4E"
    GREEN_D = "#1E4630"
    GREEN_L = "#8FBF6A"
    GREEN_XL= "#C8E08A"
    # 荧光
    NEON    = "#C6F432"
    NEON_D  = "#8FBF1F"
    # 靛
    INDIGO  = "#1F3A5F"
    INDIGO_D= "#0E1E36"


# ── 字体族（CSS 名字，用于小字）────────────────────────
SERIF_CN  = "'Noto Serif SC','Source Han Serif SC',serif"
SANS_CN   = "'Noto Sans SC','Source Han Sans SC',sans-serif"
KAI       = "'STKaiti','KaiTi',serif"
SERIF_EN  = "'Playfair Display',Georgia,serif"
SANS_EN   = "'Inter','Helvetica Neue',Arial,sans-serif"
COND_EN   = "'Barlow Condensed','Arial Narrow',sans-serif"
MONO      = "'Source Code Pro',Consolas,monospace"


# ── 纹理 defs ──────────────────────────────────────────
def grain_defs(seed=7, strength=0.9, tint=(0.38, 0.31, 0.22), bias=-0.32):
    """纸纹颗粒。返回 (filter定义, pattern定义, patternId)"""
    f = f'''<filter id="turb{seed}" x="0" y="0" width="100%" height="100%">
    <feTurbulence type="fractalNoise" baseFrequency="0.9" numOctaves="3" seed="{seed}" stitchTiles="stitch"/>
    <feColorMatrix type="matrix" values="0 0 0 0 {tint[0]}  0 0 0 0 {tint[1]}  0 0 0 0 {tint[2]}  0 0 0 {strength} {bias}"/>
  </filter>
  <pattern id="grain{seed}" width="520" height="520" patternUnits="userSpaceOnUse">
    <rect width="520" height="520" filter="url(#turb{seed})"/>
  </pattern>'''
    return f, f"grain{seed}"


def white_grain_defs(seed=3, strength=1.6, bias=-0.5):
    """白色颗粒（用于黑底上的飞白/喷溅）"""
    f = f'''<filter id="wturb{seed}" x="0" y="0" width="100%" height="100%">
    <feTurbulence type="fractalNoise" baseFrequency="1.4" numOctaves="2" seed="{seed}" stitchTiles="stitch"/>
    <feColorMatrix type="matrix" values="0 0 0 0 1  0 0 0 0 1  0 0 0 0 1  0 0 0 {strength} {bias}"/>
  </filter>
  <pattern id="wgrain{seed}" width="420" height="420" patternUnits="userSpaceOnUse">
    <rect width="420" height="420" filter="url(#wturb{seed})"/>
  </pattern>'''
    return f, f"wgrain{seed}"


def coarse_grain_defs(seed=11, base=0.35, tint=(0.1, 0.08, 0.06), strength=1.1, bias=-0.2, size=700):
    """粗颗粒（喷溅 / 油墨感）"""
    f = f'''<filter id="cturb{seed}" x="0" y="0" width="100%" height="100%">
    <feTurbulence type="fractalNoise" baseFrequency="{base}" numOctaves="3" seed="{seed}" stitchTiles="stitch"/>
    <feColorMatrix type="matrix" values="0 0 0 0 {tint[0]}  0 0 0 0 {tint[1]}  0 0 0 0 {tint[2]}  0 0 0 {strength} {bias}"/>
  </filter>
  <pattern id="cgrain{seed}" width="{size}" height="{size}" patternUnits="userSpaceOnUse">
    <rect width="{size}" height="{size}" filter="url(#cturb{seed})"/>
  </pattern>'''
    return f, f"cgrain{seed}"


def vignette_defs(id="vig", cx="50%", cy="44%", r="80%", start=".58", color="#4A3218", alpha=".17"):
    return f'''<radialGradient id="{id}" cx="{cx}" cy="{cy}" r="{r}">
    <stop offset="{start}" stop-color="#000" stop-opacity="0"/>
    <stop offset="1" stop-color="{color}" stop-opacity="{alpha}"/>
  </radialGradient>'''


def paint_defs(id="paint", seed=21, base="0.012 0.06", scale=90):
    """油画/水粉笔触位移滤镜，用于让硬边几何带手工感"""
    return f'''<filter id="{id}" x="-5%" y="-5%" width="110%" height="110%">
    <feTurbulence type="fractalNoise" baseFrequency="{base}" numOctaves="3" seed="{seed}" result="n"/>
    <feDisplacementMap in="SourceGraphic" in2="n" scale="{scale}" xChannelSelector="R" yChannelSelector="G"/>
  </filter>'''


# ── 文字自适应 ─────────────────────────────────────────
def fit(s, key, wght, maxw, size, x, y, tracking=0, anchor="start", min_size=8):
    """整串文字缩放到不超过 maxw 宽度。返回 (d, bbox, 实际字号, 实际宽度)"""
    from lib.glyph import text_d
    d, bb, w = text_d(s, key, wght, size, x, y, anchor=anchor, tracking=tracking)
    if w > maxw and w > 0:
        k = maxw / w
        size = max(min_size, size * k)
        tracking = tracking * k
        d, bb, w = text_d(s, key, wght, size, x, y, anchor=anchor, tracking=tracking)
    return d, bb, size, w


# ── 竖排文字 ───────────────────────────────────────────
def vtext(x, y, s, size, fill, font=SERIF_CN, weight=400, gap=1.18,
          opacity=None, cls="", extra=""):
    """竖排：每字一行，自上而下。y 为首字基线。返回 svg 片段。"""
    o = f' opacity="{opacity}"' if opacity is not None else ""
    c = f' class="{cls}"' if cls else ""
    out = [f'<g{c}{o} font-family="{font}" font-weight="{weight}" font-size="{size}" '
           f'fill="{fill}" text-anchor="middle"{extra}>']
    for i, ch in enumerate(s):
        yy = y + i * size * gap
        out.append(f'<text x="{x}" y="{yy}">{ch}</text>')
    out.append("</g>")
    return "".join(out)


def vtext_path(x, y, s, size, fill, key="serif-heavy", wght=None, gap=1.06,
               opacity=None, cls="", from_lib=None):
    """竖排，用字形轮廓（不依赖系统字体）。y 为首字字身顶部。"""
    from lib.glyph import glyph
    o = f' opacity="{opacity}"' if opacity is not None else ""
    c = f' class="{cls}"' if cls else ""
    out = [f'<g{c}{o} fill="{fill}">']
    for i, ch in enumerate(s):
        d, bb, _ = glyph(ch, key, wght, size, x, y + size * 0.88 + i * size * gap, anchor="middle")
        out.append(f'<path d="{d}"/>')
    out.append("</g>")
    return "".join(out)


# ── 裁切线 ─────────────────────────────────────────────
def crop_marks(color=P.INK, inset=60, ln=64, sw=2, opacity=".45", cls=""):
    c = f' class="{cls}"' if cls else ""
    return f'''<g{c} stroke="{color}" stroke-width="{sw}" opacity="{opacity}" fill="none">
  <path d="M{inset},{inset+ln} V{inset} H{inset+ln}"/>
  <path d="M{W-inset-ln},{inset} H{W-inset} V{inset+ln}"/>
  <path d="M{inset},{H-inset-ln} V{H-inset} H{inset+ln}"/>
  <path d="M{W-inset-ln},{H-inset} H{W-inset} V{H-inset-ln}"/>
</g>'''


# ── 烟花（线描放射）────────────────────────────────────
def firework(cx, cy, r, color, n=24, sw=2.5, seed=1, inner=0.28,
             dash=None, cls="", opacity=None):
    """线描烟花：n 条放射短线，末端可带小圆点。"""
    import random
    rnd = random.Random(seed)
    o = f' opacity="{opacity}"' if opacity is not None else ""
    c = f' class="{cls}"' if cls else ""
    out = [f'<g{c} stroke="{color}" stroke-width="{sw}" stroke-linecap="round" fill="none"{o}>']
    for i in range(n):
        a = 2 * math.pi * i / n + rnd.uniform(-0.04, 0.04)
        r0 = r * (inner + rnd.uniform(0, 0.1))
        r1 = r * rnd.uniform(0.78, 1.0)
        x0, y0 = cx + r0 * math.cos(a), cy + r0 * math.sin(a)
        x1, y1 = cx + r1 * math.cos(a), cy + r1 * math.sin(a)
        out.append(f'<line x1="{x0:.1f}" y1="{y0:.1f}" x2="{x1:.1f}" y2="{y1:.1f}"/>')
        if rnd.random() < 0.55:
            rr = sw * 1.5
            out.append(f'<circle cx="{x1:.1f}" cy="{y1:.1f}" r="{rr:.1f}" fill="{color}" stroke="none"/>')
    out.append("</g>")
    return "".join(out)


# ── 燕子剪影 ───────────────────────────────────────────
def swallow(x, y, s=1.0, fill=P.INK, rot=0, cls="", opacity=None, flip=False):
    """雨燕剪影。s 为缩放，rot 为角度（度）。"""
    o = f' opacity="{opacity}"' if opacity is not None else ""
    c = f' class="{cls}"' if cls else ""
    sx = -s if flip else s
    return f'''<g{c}{o} transform="translate({x},{y}) rotate({rot}) scale({sx},{s})">
  <path fill="{fill}" d="M0,0
    C-8,-10 -26,-22 -52,-30 C-40,-18 -28,-8 -18,-2
    C-30,2 -46,10 -60,24 C-40,18 -24,14 -12,12
    C-10,22 -14,36 -24,52 C-8,40 2,28 8,16
    C14,14 20,12 26,12 C22,6 18,2 14,0
    C20,-4 30,-12 40,-24 C26,-16 12,-8 4,-2 Z"/>
</g>'''


# ── 梅花枝 ─────────────────────────────────────────────
def plum_branch(x0, y0, x1, y1, seed=5, color=P.INK, bloom=P.RED,
                sw=9, n=14, cls="", opacity=None):
    """墨梅枝干 + 红花。"""
    import random
    rnd = random.Random(seed)
    o = f' opacity="{opacity}"' if opacity is not None else ""
    c = f' class="{cls}"' if cls else ""
    out = [f'<g{c}{o}>']
    # 主干：一条带抖动的折线
    pts = []
    steps = 9
    for i in range(steps + 1):
        t = i / steps
        px = x0 + (x1 - x0) * t + rnd.uniform(-38, 38) * (0.3 + t)
        py = y0 + (y1 - y0) * t + rnd.uniform(-30, 30)
        pts.append((px, py))
    d = f"M{pts[0][0]:.0f},{pts[0][1]:.0f}"
    for i in range(1, len(pts)):
        d += f" L{pts[i][0]:.0f},{pts[i][1]:.0f}"
    out.append(f'<path d="{d}" stroke="{color}" stroke-width="{sw}" fill="none" '
               f'stroke-linecap="round" stroke-linejoin="round"/>')
    # 侧枝
    for i in range(2, len(pts) - 1):
        if rnd.random() < 0.75:
            a = rnd.uniform(0.3, 1.2) * (1 if rnd.random() < 0.5 else -1)
            ln = rnd.uniform(90, 230)
            bx = pts[i][0] + ln * math.cos(a)
            by = pts[i][1] - abs(ln * math.sin(a)) * rnd.choice([1, 1, -0.5])
            out.append(f'<path d="M{pts[i][0]:.0f},{pts[i][1]:.0f} L{bx:.0f},{by:.0f}" '
                       f'stroke="{color}" stroke-width="{sw*0.42:.1f}" fill="none" stroke-linecap="round"/>')
            # 侧枝上的花
            for k in range(rnd.randint(1, 3)):
                t = rnd.uniform(0.3, 1.0)
                fx = pts[i][0] + (bx - pts[i][0]) * t
                fy = pts[i][1] + (by - pts[i][1]) * t
                out.append(_bloom(fx, fy, rnd.uniform(15, 30), bloom, rnd))
    # 主干上的花
    for i in range(n):
        t = rnd.uniform(0.12, 1.0)
        idx = min(int(t * steps), steps - 1)
        fx = pts[idx][0] + rnd.uniform(-46, 46)
        fy = pts[idx][1] + rnd.uniform(-46, 46)
        out.append(_bloom(fx, fy, rnd.uniform(16, 34), bloom, rnd))
    out.append("</g>")
    return "".join(out)


def _bloom(x, y, r, color, rnd):
    """五瓣梅花"""
    rot = rnd.uniform(0, 72)
    out = [f'<g transform="translate({x:.0f},{y:.0f}) rotate({rot:.0f})">']
    for i in range(5):
        a = 72 * i
        out.append(f'<circle cx="{r*0.55:.1f}" cy="0" r="{r*0.62:.1f}" fill="{color}" '
                   f'transform="rotate({a})"/>')
    out.append(f'<circle cx="0" cy="0" r="{r*0.26:.1f}" fill="#F0D28C"/>')
    out.append("</g>")
    return "".join(out)


# ── HTML 骨架 ──────────────────────────────────────────
def html_shell(svg, title, sub, extra_css="", extra_js="", body_cls=""):
    """带 GSAP 入场动画的成品页。extra_js 里可用 tl（GSAP 时间轴）。"""
    return f'''<!DOCTYPE html>
<html lang="zh-CN">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>{title}</title>
<script src="../vendor/gsap.min.js"></script>
<style>
  html,body{{margin:0;padding:0;background:#141210;}}
  #stage{{width:100vw;min-height:100vh;display:flex;align-items:center;justify-content:center;padding:24px;box-sizing:border-box;}}
  #poster{{width:min(74vw,calc((100vh - 96px) * 2 / 3));aspect-ratio:2/3;box-shadow:0 30px 90px rgba(0,0,0,.6);overflow:hidden;}}
  #poster svg{{width:100%;height:100%;display:block;}}
  #bar{{position:fixed;left:0;right:0;bottom:0;height:52px;display:flex;gap:14px;align-items:center;justify-content:center;
        font:13px/1 'Noto Serif SC',serif;color:#b9b0a0;background:rgba(15,13,11,.86);backdrop-filter:blur(8px);letter-spacing:.18em;}}
  #bar button{{font:inherit;letter-spacing:.18em;color:#EDE6D8;background:transparent;border:1px solid #6d655a;
        padding:8px 20px;cursor:pointer;border-radius:2px;}}
  #bar button:hover{{background:#EDE6D8;color:#17140F;}}
  {extra_css}
  @media print{{
    @page{{size:20cm 30cm;margin:0;}}
    html,body{{background:#fff;}}
    #stage{{padding:0;display:block;}}
    #poster{{width:20cm;height:30cm;box-shadow:none;}}
    #bar{{display:none;}}
  }}
</style>
</head>
<body class="{body_cls}">
<div id="stage"><div id="poster">
{svg}
</div></div>
<div id="bar">
  <span>{sub}</span>
  <button id="replay">重播</button>
  <button id="print">打印 / 存 PDF</button>
</div>
<script>
(function(){{
  if(!window.gsap) return;
  gsap.config({{nullTargetWarn:false}});
  var tl = gsap.timeline({{defaults:{{ease:'power3.out'}}}});
  {extra_js}
  var st=document.getElementById('stage');
  st.addEventListener('mousemove',function(e){{
    var r=st.getBoundingClientRect();
    var dx=(e.clientX-r.width/2)/r.width, dy=(e.clientY-r.height/2)/r.height;
    var P=document.getElementById('poster');
    gsap.to(P.querySelectorAll('.par'),{{x:dx*18,y:dy*12,duration:.9,ease:'power2.out',overwrite:'auto'}});
  }});
  document.getElementById('replay').onclick=function(){{tl.restart();}};
  document.getElementById('print').onclick=function(){{window.print();}};
  // 兜底：后台标签页 / 帧被节流时强制落到成品态
  setTimeout(function(){{ if(tl.progress()<1) tl.progress(1); }}, 7000);
  if(window.matchMedia && matchMedia('(prefers-reduced-motion: reduce)').matches) tl.progress(1);
}})();
</script>
</body>
</html>
'''


def render_html(svg, bg=P.PAPER):
    """供无头浏览器精确截图：2362x3543，1:1 像素，无动画。"""
    return f'''<!DOCTYPE html><html><head><meta charset="UTF-8">
<style>html,body{{margin:0;padding:0;background:{bg};overflow:hidden}}
svg{{display:block;width:2362px;height:3543px}}
.a{{opacity:1!important;transform:none!important}}
</style></head>
<body>{svg}</body></html>'''
