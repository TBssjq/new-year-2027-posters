# -*- coding: utf-8 -*-
"""把 _shot_*.png 写成 300dpi / RGB 的 PNG + JPG，并生成联系表。"""
import glob
import os
import sys

from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "out")

PX = (2362, 3543)

flt = sys.argv[1:]


def main():
    for sub in ("png", "jpg"):
        os.makedirs(os.path.join(OUT, sub), exist_ok=True)
    shots = sorted(glob.glob(os.path.join(OUT, "_shot_*.png")))
    done = []
    for s in shots:
        name = os.path.basename(s)[len("_shot_"):-len(".png")]
        if flt and not any(f in name for f in flt):
            continue
        im = Image.open(s).convert("RGB")
        if im.size != PX:
            im = im.resize(PX, Image.LANCZOS)
        png = os.path.join(OUT, "png", name + ".png")
        jpg = os.path.join(OUT, "jpg", name + ".jpg")
        im.save(png, dpi=(300, 300), optimize=True)
        im.save(jpg, dpi=(300, 300), quality=95, subsampling=0, optimize=True)
        done.append((name, im))
        print(f"EXPORT {name}  {im.size} {im.mode}  png={os.path.getsize(png)//1024}KB jpg={os.path.getsize(jpg)//1024}KB")
    if done:
        sheet(done)


def sheet(items, cols=5, tw=400):
    """联系表预览"""
    th = int(tw * PX[1] / PX[0])
    rows = (len(items) + cols - 1) // cols
    pad = 16
    W = cols * tw + (cols + 1) * pad
    H = rows * th + (rows + 1) * pad
    canvas = Image.new("RGB", (W, H), (20, 18, 16))
    for i, (name, im) in enumerate(items):
        r, c = divmod(i, cols)
        t = im.resize((tw, th), Image.LANCZOS)
        canvas.paste(t, (pad + c * (tw + pad), pad + r * (th + pad)))
    p = os.path.join(OUT, "_sheet.jpg")
    canvas.save(p, quality=88)
    print("SHEET", p, canvas.size)


if __name__ == "__main__":
    main()
