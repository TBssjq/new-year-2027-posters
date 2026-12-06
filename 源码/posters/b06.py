# -*- coding: utf-8 -*-
"""B06 · 落雪 —— 冬夜落雪。

深靛蓝的夜空，三层雪：近处的雪大而虚（失焦），中景清晰，远处的雪细如尘。
底部一线暖光，是屋里的灯。
「元旦」二字在雪里，安静，不抢。
"""
import os
import sys
import math

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from lib.kit import *
from lib.glyph import glyph, text_d

NAME = "B06_落雪"

VERT = """
varying vec2 vUv;
void main(){ vUv = uv; gl_Position = vec4(position.xy, 0.0, 1.0); }
"""

FRAG = """
precision highp float;
varying vec2 vUv;
uniform float uTime;

float hash(vec2 p){
  p = fract(p*vec2(123.34, 456.21));
  p += dot(p, p+45.32);
  return fract(p.x*p.y);
}

// 一层雪：grid 分格，每格一个雪花，带下落与横向漂移
float snowLayer(vec2 uv, float grid, float speed, float size, float seed){
  vec2 g = uv * grid;
  g.y += uTime * speed;
  g.x += sin(uTime*0.6 + g.y*0.6 + seed) * 0.18;
  vec2 id = floor(g);
  vec2 f  = fract(g) - 0.5;
  float r = hash(id + seed);
  if(r < 0.55) return 0.0;                       // 不是每格都有雪
  vec2 off = vec2(hash(id+seed*1.7)-0.5, hash(id+seed*2.3)-0.5) * 0.6;
  float d = length(f - off);
  float s = size * (0.55 + 0.9*hash(id+seed*3.1));
  return smoothstep(s, s*0.25, d);
}

// 雪坡轮廓
float hill(float x, float base, float amp, float f, float ph){
  return base + amp*(0.62*sin(x*f+ph) + 0.38*sin(x*f*2.3+ph*1.7));
}

void main(){
  vec2 uv = vUv;
  float y = 1.0 - uv.y;

  // ── 夜空：深靛 → 底部一线暖光 ──
  vec3 top  = vec3(0.028, 0.040, 0.085);
  vec3 mid  = vec3(0.070, 0.105, 0.185);
  vec3 low  = vec3(0.130, 0.170, 0.255);
  vec3 col = mix(low, mid, smoothstep(0.0, 0.45, y));
  col = mix(col, top, smoothstep(0.35, 1.0, y));
  // 底部屋灯的暖光
  col += vec3(0.90, 0.52, 0.24) * exp(-y*7.5) * 0.30;
  col += vec3(1.00, 0.72, 0.42) * exp(-y*26.0) * 0.22;

  // ── 雪：三层 ──
  float s = 0.0;
  s += snowLayer(uv, 46.0, 0.050, 0.040, 1.0) * 0.95;   // 远：细密
  s += snowLayer(uv, 26.0, 0.075, 0.055, 2.0) * 0.85;   // 中
  s += snowLayer(uv, 14.0, 0.105, 0.075, 3.0) * 0.55;   // 近：大而虚
  // 近处雪加一点失焦的柔边
  float soft = snowLayer(uv + vec2(0.003,0.0), 14.0, 0.105, 0.075, 3.0) * 0.25;

  // ── 雪坡：三层，夜色里的蓝白 ──
  float h1 = hill(uv.x, 0.305, 0.020, 5.2, 0.4);
  float h2 = hill(uv.x, 0.238, 0.024, 4.1, 2.1);
  float h3 = hill(uv.x, 0.165, 0.028, 3.3, 4.0);
  vec3 sc1 = mix(vec3(0.30,0.37,0.52), vec3(0.44,0.52,0.68), smoothstep(h1, h1-0.10, uv.y));
  vec3 sc2 = mix(vec3(0.50,0.59,0.74), vec3(0.66,0.74,0.86), smoothstep(h2, h2-0.10, uv.y));
  vec3 sc3 = mix(vec3(0.70,0.78,0.89), vec3(0.86,0.91,0.96), smoothstep(h3, h3-0.12, uv.y));
  col = mix(col, sc1, 1.0 - smoothstep(h1-0.004, h1, uv.y));
  col = mix(col, sc2, 1.0 - smoothstep(h2-0.004, h2, uv.y));
  col = mix(col, sc3, 1.0 - smoothstep(h3-0.004, h3, uv.y));
  // 屋灯在近处雪面上的一点暖反射
  col += vec3(0.95,0.60,0.32) * exp(-y*9.0) * 0.10 * (1.0 - smoothstep(h3-0.004, h3, uv.y));

  col += vec3(0.94, 0.96, 1.0) * (s + soft);

  // 胶片颗粒
  float g = hash(uv*vec2(1600.0,2400.0) + uTime);
  col += (g-0.5)*0.034;

  vec2 q = uv - 0.5;
  col *= 1.0 - dot(q,q)*0.48;

  gl_FragColor = vec4(col, 1.0);
}
"""


def footprints(n=15):
    """雪坡上一行走向远方的脚印：近大远小，沿一条 S 形曲线。"""
    out = []
    X0, Y0, DX, DY = 1520.0, 2650.0, -800.0, -520.0
    for i in range(n):
        t = i / (n - 1.0)
        y = Y0 + DY * t
        x = X0 + DX * t + 92.0 * math.sin(t * math.pi * 1.25)
        s = 37.0 * (1.0 - 0.68 * t)
        side = 1 if i % 2 == 0 else -1
        t2 = min(1.0, t + 0.02)
        y2 = Y0 + DY * t2
        x2 = X0 + DX * t2 + 92.0 * math.sin(t2 * math.pi * 1.25)
        ang = math.degrees(math.atan2(y2 - y, x2 - x)) + 90.0
        nx, ny = math.cos(math.radians(ang - 90)), math.sin(math.radians(ang - 90))
        px, py = x + side * s * 0.55 * nx, y + side * s * 0.55 * ny
        op = 0.95 * (1.0 - 0.40 * t)
        out.append(f'<ellipse cx="{px:.1f}" cy="{py:.1f}" rx="{s*0.40:.1f}" ry="{s*0.64:.1f}" '
                   f'fill="#4A6288" opacity="{op:.2f}" transform="rotate({ang:.1f} {px:.1f} {py:.1f})"/>')
    return "".join(out)


def body(anim=False):
    a = ' class="a"' if anim else ""
    p = []
    # 脚印
    p.append(f'<g id="steps"{a}>{footprints()}</g>')

    # 「元旦」：大号细宋体，居中偏上，安静
    d_yuan, _, _ = glyph("元", "serif", 300, 300, 1000, 1010, anchor="middle")
    d_dan, _, _ = glyph("旦", "serif", 300, 300, 1000, 1340, anchor="middle")
    p.append(f'<g id="words"{a} fill="#F2F5FA" opacity=".94"><path d="{d_yuan}"/><path d="{d_dan}"/></g>')

    p.append(f'''<g id="top"{a} fill="#E8EEF8">
      <text x="200" y="210" font-family="{SERIF_CN}" font-weight="500" font-size="46" letter-spacing="34">元旦</text>
      <text x="{W-200}" y="210" text-anchor="end" font-family="{SERIF_EN}" font-size="30" letter-spacing="14" opacity=".72">NEW YEAR&#8217;S DAY</text>
    </g>''')

    # 底部压在雪上，用深靛
    p.append(f'<line id="bl"{a} x1="200" y1="2700" x2="{W-200}" y2="2700" stroke="#1C2740" stroke-width="2" opacity=".35"/>')
    p.append(f'''<g id="foot"{a} fill="#1C2740">
      <text x="200" y="2790" font-family="{SERIF_EN}" font-weight="400" font-size="78" letter-spacing="6">2027.01.01</text>
      <text x="{W-200}" y="2790" text-anchor="end" font-family="{SERIF_CN}" font-size="36" letter-spacing="10" opacity=".8">星期五 · 丙午年十一月廿四</text>
    </g>''')
    return "\n".join(p)


def build_svg():
    return (f'<?xml version="1.0" encoding="UTF-8"?>\n'
            f'<svg xmlns="http://www.w3.org/2000/svg" width="20cm" height="30cm" '
            f'viewBox="0 0 {W} {H}">\n<rect width="{W}" height="{H}" fill="#0A0F1C"/>\n'
            f'{body(False)}\n</svg>\n')


def build_html(inner_svg, static=False):
    if static:
        stage_css = "#stage{width:2362px;height:3543px;display:block;padding:0;margin:0;}"
        poster_css = "#poster{position:relative;width:2362px;height:3543px;overflow:hidden;background:#0A0F1C;}"
        bar_css = "#bar{display:none;}"
        anim = ""
    else:
        stage_css = ("#stage{width:100vw;min-height:100vh;display:flex;align-items:center;"
                     "justify-content:center;padding:24px;box-sizing:border-box;}")
        poster_css = ("#poster{position:relative;width:min(74vw,calc((100vh - 96px) * 2 / 3));aspect-ratio:2/3;"
                      "box-shadow:0 30px 90px rgba(0,0,0,.65);overflow:hidden;background:#0A0F1C;}")
        bar_css = ("#bar{position:fixed;left:0;right:0;bottom:0;height:52px;display:flex;gap:14px;"
                   "align-items:center;justify-content:center;font:13px/1 'Noto Serif SC',serif;color:#b9b0a0;"
                   "background:rgba(8,10,16,.86);backdrop-filter:blur(8px);letter-spacing:.18em;}"
                   "#bar button{font:inherit;letter-spacing:.18em;color:#EDE6D8;background:transparent;"
                   "border:1px solid #55606E;padding:8px 20px;cursor:pointer;border-radius:2px;}"
                   "#bar button:hover{background:#EDE6D8;color:#0A0F1C;}")
        anim = '''
  var tt=0;
  gsap.ticker.add(function(){ tt+=0.016; mat.uniforms.uTime.value=tt; renderer.render(scene,camera); });
  tl.from('#poster #words',{opacity:0, y:30, duration:1.6, ease:'power3.out'})
    .from('#poster #steps',{opacity:0, duration:2.2, ease:'power1.inOut'}, '-=1.2')
    .from('#poster #top',  {opacity:0, y:-20, duration:1.2}, '-=1.6')
    .from('#poster #bl',   {scaleX:0, transformOrigin:'0% 50%', duration:1.2}, '-=1.0')
    .from('#poster #foot', {opacity:0, y:24, duration:1.2}, '-=0.9');
'''
    return f'''<!DOCTYPE html>
<html lang="zh-CN">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>元旦 2027 · 落雪</title>
<script src="../vendor/gsap.min.js"></script>
<script src="../vendor/three.min.js"></script>
<style>
  html,body{{margin:0;padding:0;background:#0A0F1C;}}
  {stage_css}
  {poster_css}
  #poster canvas,#poster svg{{position:absolute;inset:0;width:100%;height:100%;display:block;}}
  {bar_css}
  @media print{{ @page{{size:20cm 30cm;margin:0;}} #bar{{display:none;}} #stage{{padding:0;display:block;}}
    #poster{{width:20cm;height:30cm;box-shadow:none;}} }}
</style>
</head>
<body>
<div id="stage"><div id="poster">
  <canvas id="gl"></canvas>
  <svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}">
  {inner_svg}
  </svg>
</div></div>
<div id="bar">
  <span>B06 落雪 · Three.js WebGL · 20×30cm · 300dpi · RGB</span>
  <button id="replay">重播</button>
  <button id="print">打印 / 存 PDF</button>
</div>
<script>
(function(){{
  var canvas=document.getElementById('gl');
  var poster=document.getElementById('poster');
  var W=poster.clientWidth||2362, H=poster.clientHeight||3543;
  var renderer=new THREE.WebGLRenderer({{canvas:canvas, antialias:true, preserveDrawingBuffer:true}});
  renderer.setPixelRatio(1);
  renderer.setSize(W,H,false);
  var scene=new THREE.Scene();
  var camera=new THREE.OrthographicCamera(-1,1,1,-1,0,1);
  var mat=new THREE.ShaderMaterial({{
    uniforms:{{ uTime:{{value:0.0}} }},
    vertexShader:{VERT!r},
    fragmentShader:{FRAG!r}
  }});
  scene.add(new THREE.Mesh(new THREE.PlaneGeometry(2,2), mat));
  renderer.render(scene,camera);
  if(!window.gsap) return;
  gsap.config({{nullTargetWarn:false}});
  var tl=gsap.timeline({{defaults:{{ease:'power3.out'}}}});
  {anim}
  document.getElementById('replay').onclick=function(){{tl.restart();}};
  document.getElementById('print').onclick=function(){{window.print();}};
  setTimeout(function(){{ if(tl.progress()<1) tl.progress(1); }},7000);
  if(window.matchMedia && matchMedia('(prefers-reduced-motion: reduce)').matches) tl.progress(1);
}})();
</script>
</body>
</html>
'''


def build():
    here = os.path.dirname(os.path.abspath(__file__))
    out = os.path.join(os.path.dirname(here), "out")
    s = build_svg()
    open(os.path.join(out, "svg", NAME + ".svg"), "w", encoding="utf-8").write(s)
    open(os.path.join(out, "html", NAME + ".html"), "w", encoding="utf-8").write(build_html(body(True), False))
    open(os.path.join(out, "html", "_r_" + NAME + ".html"), "w", encoding="utf-8").write(build_html(body(False), True))
    print("built", NAME)


if __name__ == "__main__":
    build()
