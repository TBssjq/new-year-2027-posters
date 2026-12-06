# -*- coding: utf-8 -*-
"""B02 · 晨曦「旦」—— 摄影感日出（Three.js 着色器）。

「旦」的本义就是日出地平线。这张不画字形，只画那个字的意思：
海天交界处一轮刚露头的太阳，海面上一道被波纹打碎的光带。
文字全部让给画面——只在暗部放极小的白字。
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from lib.kit import *
from lib.glyph import glyph, text_d

NAME = "B02_晨曦旦"

SUN_UV = (0.5, 0.545)       # 太阳圆心（uv，y 向下）
HORIZON = 0.52              # 地平线（自底向上）

VERT = """
varying vec2 vUv;
void main(){ vUv = uv; gl_Position = vec4(position.xy, 0.0, 1.0); }
"""

FRAG = """
precision highp float;
varying vec2 vUv;
uniform float uTime;
uniform vec2  uSun;
uniform float uAspect;
uniform float uHz;

float hash(vec2 p){
  p = fract(p*vec2(123.34, 456.21));
  p += dot(p, p+45.32);
  return fract(p.x*p.y);
}
float noise(vec2 p){
  vec2 i=floor(p), f=fract(p);
  f=f*f*(3.0-2.0*f);
  float a=hash(i), b=hash(i+vec2(1.0,0.0)), c=hash(i+vec2(0.0,1.0)), d=hash(i+vec2(1.0,1.0));
  return mix(mix(a,b,f.x), mix(c,d,f.x), f.y);
}
float fbm(vec2 p){
  float v=0.0, a=0.5;
  for(int i=0;i<5;i++){ v+=a*noise(p); p*=2.03; a*=0.5; }
  return v;
}

void main(){
  vec2 uv = vUv;
  float y = 1.0 - uv.y;
  float hz = uHz;

  // ── 天空：夜蓝 → 藕紫 → 蜜桃 → 暖金 ──
  vec3 top   = vec3(0.055, 0.085, 0.170);
  vec3 upper = vec3(0.210, 0.190, 0.300);
  vec3 mid   = vec3(0.640, 0.380, 0.340);
  vec3 warm  = vec3(0.960, 0.620, 0.360);
  vec3 glow  = vec3(1.000, 0.820, 0.520);

  float t = clamp((y-hz)/(1.0-hz), 0.0, 1.0);
  vec3 sky = mix(warm, mid, smoothstep(0.0, 0.26, t));
  sky = mix(sky, upper, smoothstep(0.18, 0.62, t));
  sky = mix(sky, top, smoothstep(0.50, 1.0, t));
  sky += glow * exp(-t*13.0) * 0.30;

  // 高空卷云：横向拉长的 fbm，只在上半部
  float cl = fbm(vec2(uv.x*1.8 + uTime*0.012, y*9.0));
  cl = smoothstep(0.50, 0.80, cl);
  sky = mix(sky, sky*0.62 + vec3(0.34,0.24,0.30)*0.50, cl*0.50*smoothstep(0.10, 0.55, t));

  // ── 太阳：半露在地平线上 ──
  vec2 d = (uv - uSun) * vec2(uAspect, 1.0);
  float r = length(d);
  float R = 0.068;
  float disc = smoothstep(R, R-0.0025, r);
  vec3 sunc = mix(vec3(1.0,0.98,0.90), vec3(1.0,0.70,0.34), smoothstep(0.0, R, r));
  sky = mix(sky, sunc, disc);
  sky += vec3(1.0,0.56,0.26) * exp(-r*8.5) * 0.30;
  sky += vec3(1.0,0.80,0.50) * exp(-r*24.0) * 0.20;

  // ── 海面 ──
  vec3 col = sky;
  if(y < hz){
    float k = (hz - y)/hz;                 // 0 在地平线 → 1 在底部
    vec3 sea = mix(vec3(0.560,0.300,0.220), vec3(0.030,0.048,0.085), smoothstep(0.0, 0.66, k));
    // 太阳倒影：一条随波纹抖动的光带
    float rx = (uv.x - uSun.x) * uAspect;
    float band = exp(-rx*rx*30.0);
    float rip = fbm(vec2(uv.x*11.0, y*110.0 + uTime*0.25));
    sea += vec3(1.0,0.70,0.36) * band * (0.30 + 0.70*rip) * (1.0 - k*0.70);
    // 远处细碎的波光
    float sp = smoothstep(0.70, 0.94, fbm(vec2(uv.x*18.0, y*190.0)));
    sea += vec3(0.96,0.66,0.42) * sp * 0.14 * (1.0-k);
    col = sea;
    // 海天交界压一道暗线
    col *= mix(0.62, 1.0, smoothstep(0.0, 0.010, k));
  }

  // 胶片颗粒
  float g = hash(uv*vec2(1600.0,2400.0) + uTime);
  col += (g-0.5)*0.042;

  // 暗角
  vec2 q = uv - 0.5;
  col *= 1.0 - dot(q,q)*0.52;

  gl_FragColor = vec4(pow(col, vec3(0.96)), 1.0);
}
"""


def body(anim=False):
    a = ' class="a"' if anim else ""
    p = []
    p.append(f'''<g id="top"{a} fill="#FFFFFF">
      <text x="200" y="210" font-family="{SERIF_CN}" font-weight="500" font-size="46" letter-spacing="34">元旦</text>
      <text x="{W-200}" y="210" text-anchor="end" font-family="{SERIF_EN}" font-size="30" letter-spacing="14" opacity=".78">NEW YEAR&#8217;S DAY</text>
    </g>''')

    p.append(vtext(200, 520, "海日生残夜", 46, "#FFFFFF", SERIF_CN, 300, gap=1.36, cls="a" if anim else "", opacity=".82"))
    p.append(vtext(270, 580, "江春入旧年", 46, "#FFFFFF", SERIF_CN, 300, gap=1.36, cls="a" if anim else "", opacity=".82"))

    p.append(f'<line id="bl"{a} x1="200" y1="2640" x2="{W-200}" y2="2640" stroke="#FFFFFF" stroke-width="2" opacity=".4"/>')
    p.append(f'''<g id="foot"{a} fill="#FFFFFF">
      <text x="200" y="2740" font-family="{SERIF_EN}" font-weight="400" font-size="82" letter-spacing="6">2027.01.01</text>
      <text x="200" y="2812" font-family="{SERIF_CN}" font-size="36" letter-spacing="10" opacity=".8">星期五 · 丙午年十一月廿四</text>
      <text x="{W-200}" y="2740" text-anchor="end" font-family="{SERIF_CN}" font-weight="300" font-size="44" letter-spacing="20">旦</text>
      <text x="{W-200}" y="2812" text-anchor="end" font-family="{SERIF_CN}" font-size="32" letter-spacing="12" opacity=".7">日出地平线</text>
    </g>''')
    return "\n".join(p)


def build_svg():
    return (f'<?xml version="1.0" encoding="UTF-8"?>\n'
            f'<svg xmlns="http://www.w3.org/2000/svg" width="20cm" height="30cm" '
            f'viewBox="0 0 {W} {H}">\n<rect width="{W}" height="{H}" fill="#0E1628"/>\n'
            f'{body(False)}\n</svg>\n')


def build_html(inner_svg, static=False):
    if static:
        stage_css = "#stage{width:2362px;height:3543px;display:block;padding:0;margin:0;}"
        poster_css = "#poster{position:relative;width:2362px;height:3543px;overflow:hidden;background:#0E1628;}"
        bar_css = "#bar{display:none;}"
        anim = ""
    else:
        stage_css = ("#stage{width:100vw;min-height:100vh;display:flex;align-items:center;"
                     "justify-content:center;padding:24px;box-sizing:border-box;}")
        poster_css = ("#poster{position:relative;width:min(74vw,calc((100vh - 96px) * 2 / 3));aspect-ratio:2/3;"
                      "box-shadow:0 30px 90px rgba(0,0,0,.65);overflow:hidden;background:#0E1628;}")
        bar_css = ("#bar{position:fixed;left:0;right:0;bottom:0;height:52px;display:flex;gap:14px;"
                   "align-items:center;justify-content:center;font:13px/1 'Noto Serif SC',serif;color:#b9b0a0;"
                   "background:rgba(8,12,20,.86);backdrop-filter:blur(8px);letter-spacing:.18em;}"
                   "#bar button{font:inherit;letter-spacing:.18em;color:#EDE6D8;background:transparent;"
                   "border:1px solid #55606E;padding:8px 20px;cursor:pointer;border-radius:2px;}"
                   "#bar button:hover{background:#EDE6D8;color:#0B1528;}")
        anim = '''
  var tt=0;
  gsap.ticker.add(function(){ tt+=0.005; mat.uniforms.uTime.value=tt; renderer.render(scene,camera); });
  tl.from('#poster #top',  {opacity:0, y:-20, duration:1.2})
    .from('#poster #bl',   {scaleX:0, transformOrigin:'0% 50%', duration:1.2}, '-=0.6')
    .from('#poster #foot', {opacity:0, y:24, duration:1.2}, '-=0.7');
'''
    return f'''<!DOCTYPE html>
<html lang="zh-CN">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>元旦 2027 · 晨曦旦</title>
<script src="../vendor/gsap.min.js"></script>
<script src="../vendor/three.min.js"></script>
<style>
  html,body{{margin:0;padding:0;background:#0E1628;}}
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
  <span>B02 晨曦旦 · Three.js WebGL · 20×30cm · 300dpi · RGB</span>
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
    uniforms:{{
      uTime:{{value:0.0}},
      uSun:{{value:new THREE.Vector2({SUN_UV[0]}, {1-SUN_UV[1]})}},
      uAspect:{{value:2.0/3.0}},
      uHz:{{value:{HORIZON}}}
    }},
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
