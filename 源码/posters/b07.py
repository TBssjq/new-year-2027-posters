# -*- coding: utf-8 -*-
"""B07 · 烟火 —— 长曝光烟花的摄影语言。

不是卡通烟花，是相机长曝光拍出来的那种：一根根光轨从爆心射出，
末端带重力下垂，颜色从白热过渡到金再到暗红。
「元旦」二字放在最大那朵的下方。
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from lib.kit import *
from lib.glyph import glyph, text_d

NAME = "B07_烟火"

VERT = """
varying vec2 vUv;
void main(){ vUv = uv; gl_Position = vec4(position.xy, 0.0, 1.0); }
"""

FRAG = """
precision highp float;
varying vec2 vUv;
uniform float uTime;
uniform float uAspect;

float hash(vec2 p){
  p = fract(p*vec2(123.34, 456.21));
  p += dot(p, p+45.32);
  return fract(p.x*p.y);
}
float hash1(float n){ return fract(sin(n*127.1)*43758.5453); }

// 一朵烟花：返回光的强度
// 光轨按抛物线走：Q(s) = c + dir*rr*s - (0, G*s^2)，末端自然下垂。
// 用两次不动点迭代把下垂量抬回去，反解真实角度与进度 s。
vec3 burst(vec2 p, vec2 c, float R, float n, float seed, vec3 tint, vec3 tint2){
  vec2 d = p - c;
  d.x *= uAspect;
  float G = 0.26 * R;                                  // 重力下垂量
  float s0 = clamp(length(d)/R, 0.0, 1.3);
  vec2 dd = d + vec2(0.0, G*s0*s0);
  float s1 = clamp(length(dd)/R, 0.0, 1.3);
  dd = d + vec2(0.0, G*s1*s1);
  float r = length(dd);
  float a = atan(dd.y, dd.x);

  float seg = 6.2831853 / n;
  float ia = floor(a/seg);
  float fa = a/seg - ia - 0.5;
  float rnd  = hash1(ia + seed);
  float rnd2 = hash1(ia*1.7 + seed + 3.1);
  float rr = R * (0.46 + 0.54*rnd);                    // 每条长度差得更多，彗星头散开
  float s = r / rr;

  float ad = abs(fa) * seg * r;                        // 到光轨中线的横向距离
  float w = mix(0.0016, 0.0048, clamp(s, 0.0, 1.0)) * (0.70 + 0.60*rnd2);
  float line  = smoothstep(w, w*0.25, ad);
  float along = smoothstep(0.05, 0.22, s) * (1.0 - smoothstep(0.90, 1.04, s));
  float bright = mix(0.18, 1.0, pow(clamp(s, 0.0, 1.0), 1.6));   // 末端最亮
  float fl = 0.70 + 0.30*hash1(ia*13.0 + floor(s*46.0) + seed);  // 火花闪烁
  float head = exp(-pow((s-0.95)/0.05, 2.0)) * exp(-pow(ad/(w*1.5), 2.0));
  float halo = exp(-ad/(w*2.0)) * along * bright * 0.14;
  float edge = smoothstep(0.50, 0.36, abs(fa));        // 段边界强制归零，消掉扇形台阶

  float I = (line * along * bright * fl + head * 1.0) * edge;

  vec3 col = mix(vec3(1.0,0.97,0.90), tint, smoothstep(0.10, 0.55, s));
  col = mix(col, tint2, smoothstep(0.60, 1.0, s));

  float core = exp(-r*R*34.0) * 0.28;                   // 爆心辉光
  return col * (I + halo * edge) + tint * core;
}

void main(){
  vec2 uv = vUv;
  vec2 p = uv;

  // ── 夜空：深靛，底部略暖（城市的灯）──
  float y = 1.0 - uv.y;
  vec3 col = mix(vec3(0.052,0.058,0.104), vec3(0.020,0.026,0.058), smoothstep(0.0, 1.0, y));
  col += vec3(0.62,0.32,0.17) * exp(-y*5.2) * 0.20;

  // 稀疏的星
  vec2 gq = uv * vec2(46.0, 69.0);
  vec2 gi = floor(gq);
  vec2 gf = fract(gq) - 0.5;
  float sh = hash(gi);
  if (sh > 0.93) {
    vec2 off = vec2(hash(gi+7.7), hash(gi+3.3)) - 0.5;
    float sd = length(gf - off*0.6);
    col += vec3(0.85,0.88,1.0) * smoothstep(0.06, 0.0, sd) * (sh-0.93)*9.0 * smoothstep(0.15,0.55,uv.y);
  }

  vec3 gold = vec3(1.00, 0.76, 0.36);
  vec3 gold2= vec3(0.94, 0.40, 0.18);
  vec3 rose = vec3(1.00, 0.54, 0.44);
  vec3 rose2= vec3(0.78, 0.22, 0.30);
  vec3 warm = vec3(1.00, 0.88, 0.66);
  vec3 warm2= vec3(0.96, 0.58, 0.28);

  // ── 三朵烟花：主朵居中偏上，副朵左上，小朵右上 ──
  col += burst(p, vec2(0.52, 0.68), 0.235, 40.0,  3.0, gold, gold2) * 0.92;
  col += burst(p, vec2(0.13, 0.87), 0.100, 21.0,  7.0, rose, rose2) * 0.62;
  col += burst(p, vec2(0.86, 0.85), 0.078, 17.0, 11.0, warm, warm2) * 0.50;

  // 烟：爆心下方的淡雾
  col += vec3(0.48,0.34,0.30) * exp(-length((p-vec2(0.52,0.68))*vec2(uAspect,1.0))*4.6) * 0.12;

  // 胶片颗粒
  float g = hash(uv*vec2(1600.0,2400.0) + uTime);
  col += (g-0.5)*0.036;

  vec2 q = uv - 0.5;
  col *= 1.0 - dot(q,q)*0.50;

  gl_FragColor = vec4(pow(col, vec3(0.95)), 1.0);
}
"""


def body(anim=False):
    a = ' class="a"' if anim else ""
    p = []
    # 顶部留空给烟花，不放文字

    # 「元旦」：竖排在左下留白，避开主朵光轨
    p.append(f'<g id="words"{a} fill="#F6EEDF" opacity=".94">')
    p.append(vtext_path(300, 2040, "元旦", 236, "#F6EEDF", key="serif-heavy", gap=1.12))
    p.append('</g>')
    p.append(f'<g id="sub"{a} fill="#F6EEDF">')
    p.append(f'<path d="M436,2066 V2560" stroke="#F6EEDF" stroke-width="1.4" opacity=".40"/>')
    p.append(vtext(492, 2092, "新岁启封万象更新", 35, "#F6EEDF", SERIF_CN, 400, gap=1.60, opacity=".78"))
    p.append('</g>')

    p.append(f'<line id="bl"{a} x1="200" y1="2700" x2="{W-200}" y2="2700" stroke="#F6EEDF" stroke-width="2" opacity=".28"/>')
    p.append(f'''<g id="foot"{a} fill="#F6EEDF">
      <text x="200" y="2792" font-family="{SERIF_EN}" font-weight="400" font-size="78" letter-spacing="6">2027.01.01</text>
      <text x="1000" y="2790" text-anchor="middle" font-family="{SERIF_CN}" font-size="34" letter-spacing="10" opacity=".80">星期五 · 丙午年十一月廿四</text>
      <text x="{W-200}" y="2790" text-anchor="end" font-family="{SERIF_EN}" font-size="28" letter-spacing="12" opacity=".72">NEW YEAR&#8217;S DAY</text>
    </g>''')
    return "\n".join(p)


def build_svg():
    return (f'<?xml version="1.0" encoding="UTF-8"?>\n'
            f'<svg xmlns="http://www.w3.org/2000/svg" width="20cm" height="30cm" '
            f'viewBox="0 0 {W} {H}">\n<rect width="{W}" height="{H}" fill="#0A0C18"/>\n'
            f'{body(False)}\n</svg>\n')


def build_html(inner_svg, static=False):
    if static:
        stage_css = "#stage{width:2362px;height:3543px;display:block;padding:0;margin:0;}"
        poster_css = "#poster{position:relative;width:2362px;height:3543px;overflow:hidden;background:#0A0C18;}"
        bar_css = "#bar{display:none;}"
        anim = ""
    else:
        stage_css = ("#stage{width:100vw;min-height:100vh;display:flex;align-items:center;"
                     "justify-content:center;padding:24px;box-sizing:border-box;}")
        poster_css = ("#poster{position:relative;width:min(74vw,calc((100vh - 96px) * 2 / 3));aspect-ratio:2/3;"
                      "box-shadow:0 30px 90px rgba(0,0,0,.65);overflow:hidden;background:#0A0C18;}")
        bar_css = ("#bar{position:fixed;left:0;right:0;bottom:0;height:52px;display:flex;gap:14px;"
                   "align-items:center;justify-content:center;font:13px/1 'Noto Serif SC',serif;color:#b9b0a0;"
                   "background:rgba(8,9,14,.86);backdrop-filter:blur(8px);letter-spacing:.18em;}"
                   "#bar button{font:inherit;letter-spacing:.18em;color:#EDE6D8;background:transparent;"
                   "border:1px solid #55606E;padding:8px 20px;cursor:pointer;border-radius:2px;}"
                   "#bar button:hover{background:#EDE6D8;color:#0A0C18;}")
        anim = '''
  var tt=0;
  gsap.ticker.add(function(){ tt+=0.008; mat.uniforms.uTime.value=tt; renderer.render(scene,camera); });
  tl.from('#poster #words',{opacity:0, y:30, duration:1.6, ease:'power3.out'})
    .from('#poster #sub',  {opacity:0, y:24, duration:1.3}, '-=1.1')
    .from('#poster #bl',   {scaleX:0, transformOrigin:'0% 50%', duration:1.2}, '-=0.6')
    .from('#poster #foot', {opacity:0, y:24, duration:1.2}, '-=0.7');
'''
    return f'''<!DOCTYPE html>
<html lang="zh-CN">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>元旦 2027 · 烟火</title>
<script src="../vendor/gsap.min.js"></script>
<script src="../vendor/three.min.js"></script>
<style>
  html,body{{margin:0;padding:0;background:#0A0C18;}}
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
  <span>B07 烟火 · Three.js WebGL · 20×30cm · 300dpi · RGB</span>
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
    uniforms:{{ uTime:{{value:0.0}}, uAspect:{{value:2.0/3.0}} }},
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
