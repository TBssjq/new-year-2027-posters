# -*- coding: utf-8 -*-
"""公共渲染管线：无头 Edge 精确截图 → 300dpi / RGB 导出。

用法：
    from lib.render import shoot, export
    shoot(dir)                 # 截 _render.html → _shot.png
    export(dir, name, out)     # 写 300dpi PNG/JPG
"""
import os
import subprocess
from PIL import Image

EDGE = r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe"
PX = (2362, 3543)          # 20 x 30 cm @ 300 dpi
VIEW = (2000, 3000)        # SVG viewBox


def shoot(html_path, png_path, w=PX[0], h=PX[1], budget=14000):
    """无头 Edge 精确截图。budget 为虚拟时间预算（ms），保证动画/字体落定。"""
    if os.path.exists(png_path):
        os.remove(png_path)
    url = "file:///" + os.path.abspath(html_path).replace("\\", "/")
    args = [
        EDGE,
        "--headless=new",
        "--hide-scrollbars",
        "--force-device-scale-factor=1",
        "--disable-gpu-sandbox",
        "--allow-file-access-from-files",
        "--font-render-hinting=none",
        f"--window-size={w},{h}",
        f"--virtual-time-budget={budget}",
        f"--screenshot={png_path}",
        url,
    ]
    r = subprocess.run(args, capture_output=True, timeout=180)
    if not os.path.exists(png_path):
        raise RuntimeError("截图失败: " + (r.stderr or b"").decode("utf-8", "ignore")[:600])
    return png_path


def export(shot_path, png_path, jpg_path=None, px=PX):
    im = Image.open(shot_path).convert("RGB")
    if im.size != px:
        im = im.resize(px, Image.LANCZOS)
    im.save(png_path, dpi=(300, 300), optimize=True)
    if jpg_path:
        im.save(jpg_path, dpi=(300, 300), quality=95, subsampling=0, optimize=True)
    return im.size, im.mode


def thumb(im, path, w=708):
    h = int(w * im.size[1] / im.size[0])
    im.resize((w, h), Image.LANCZOS).save(path, quality=90)
