# -*- coding: utf-8 -*-
"""字形轮廓提取：把系统字体里的字转成 SVG path，供海报做巨字裁切 / 笔画解构。"""
import os
from fontTools.ttLib import TTFont
from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.boundsPen import BoundsPen
from fontTools.varLib.instancer import instantiateVariableFont

FONTS = "C:/Windows/Fonts/"

_FILES = {
    "serif-heavy": "Source Han Serif SC Heavy (TrueType).ttf",
    "serif":       "NotoSerifSC-VF.ttf",
    "sans":        "NotoSansSC-VF.ttf",
    "kai":         "STKAITI.TTF",
    "song":        "STSONG.TTF",
    "li":          "SIMLI.TTF",
    "hei":         "STXIHEI.TTF",
    "xingka":      "STXINGKA.TTF",
    "hupo":        "STHUPO.TTF",
    "xinwei":      "STXINWEI.TTF",
    "caiyun":      "STCAIYUN.TTF",
    "liti":        "STLITI.TTF",
    "zhongsong":   "STZHONGS.TTF",
    "fangsong":    "STFANGSO.TTF",
    "simkai":      "simkai.ttf",
    "simfang":     "simfang.ttf",
    "simhei":      "simhei.ttf",
    "deng":        "Deng.ttf",
    "dengb":       "Dengb.ttf",
    "playfair-black":  "PlayfairDisplay-Black.ttf",
    "playfair":        "PlayfairDisplay-Regular.ttf",
    "playfair-italic": "PlayfairDisplay-Italic.ttf",
    "playfair-med":    "PlayfairDisplay-Medium.ttf",
    "bodoni":      "BodoniModa-VariableFont_opsz,wght.ttf",
    "cormorant":   "Cormorant-VariableFont_wght.ttf",
    "inter":       "Inter-Regular.ttf",
    "inter-light": "Inter-Light.ttf",
    "inter-black": "Inter-Black.ttf",
    "barlow-black": "BarlowCondensed-Black.ttf",
    "barlow":       "BarlowCondensed-Medium.ttf",
    "anton":       "Anton-Regular.ttf",
    "bebas":       "BebasNeue-Regular.ttf",
    "abril":       "AbrilFatface-Regular.ttf",
}

_cache = {}


def _load(key, wght=None):
    """载入字体；可变字体可指定 wght 实例。"""
    ck = (key, wght)
    if ck in _cache:
        return _cache[ck]
    path = FONTS + _FILES[key]
    f = TTFont(path, fontNumber=0)
    if wght is not None and "fvar" in f:
        axes = {a.axisTag: a for a in f["fvar"].axes}
        loc = {"wght": wght}
        if "opsz" in axes:
            loc["opsz"] = axes["opsz"].maxValue
        f = instantiateVariableFont(f, loc, inplace=False)
    _cache[ck] = f
    return f


def glyph(ch, key="serif-heavy", wght=None, size=1000, x=0, y=0,
          anchor="start", tracking=0):
    """返回 (d, bbox, advance)。

    d      : SVG path 数据，y 轴已翻转为 SVG 坐标系（基线在 y）
    size   : 字号（px，对应 em）
    x,y    : 放置位置（y 为基线）
    anchor : start / middle / end
    bbox   : (xmin, ymin, xmax, ymax) 已变换到 SVG 坐标
    """
    f = _load(key, wght)
    gs = f.getGlyphSet()
    cmap = f.getBestCmap()
    gname = cmap.get(ord(ch))
    if gname is None:
        raise KeyError(f"{key} 缺字 {ch!r}")
    upm = f["head"].unitsPerEm
    s = size / upm

    adv = gs[gname].width * s
    ox = x
    if anchor == "middle":
        ox = x - adv / 2
    elif anchor == "end":
        ox = x - adv

    pen = SVGPathPen(gs, ntos=lambda v: ("%.2f" % v).rstrip("0").rstrip("."))
    gs[gname].draw(pen)
    raw = pen.getCommands()

    # 手工变换：x' = ox + s*X ; y' = y - s*Y
    import re
    def tx(m):
        cmd, args = m.group(1), m.group(2)
        nums = [float(v) for v in re.findall(r"-?\d+\.?\d*(?:[eE]-?\d+)?", args)]
        out = []
        # SVGPathPen 输出 H/V 用绝对单值，需单独处理
        if cmd == "H":
            out.append("%.2f" % (ox + s * nums[0]))
        elif cmd == "V":
            out.append("%.2f" % (y - s * nums[0]))
        else:
            for i, v in enumerate(nums):
                out.append("%.2f" % ((ox + s * v) if i % 2 == 0 else (y - s * v)))
        return cmd + " ".join(out)
    d = re.sub(r"([MLHVCSQTAZmlhvcsqtaz])([^MLHVCSQTAZmlhvcsqtaz]*)", tx, raw)

    bp = BoundsPen(gs)
    gs[gname].draw(bp)
    if bp.bounds:
        xmin, ymin, xmax, ymax = bp.bounds
        bbox = (ox + s * xmin, y - s * ymax, ox + s * xmax, y - s * ymin)
    else:
        bbox = (ox, y, ox, y)
    return d, bbox, adv


def text_d(s, key="serif-heavy", wght=None, size=1000, x=0, y=0,
           anchor="start", tracking=0):
    """整串文字转成单条 path。tracking 为额外字距（px）。返回 (d, bbox, total_advance)"""
    f = _load(key, wght)
    gs = f.getGlyphSet()
    cmap = f.getBestCmap()
    upm = f["head"].unitsPerEm
    sc = size / upm

    advs = [gs[cmap[ord(c)]].width * sc for c in s]
    total = sum(advs) + tracking * (len(s) - 1)
    ox = x
    if anchor == "middle":
        ox = x - total / 2
    elif anchor == "end":
        ox = x - total

    parts = []
    cur = ox
    x0 = y0 = 1e9
    x1 = y1 = -1e9
    for c, a in zip(s, advs):
        d, bb, _ = glyph(c, key, wght, size, cur, y)
        parts.append(d)
        x0, y0 = min(x0, bb[0]), min(y0, bb[1])
        x1, y1 = max(x1, bb[2]), max(y1, bb[3])
        cur += a + tracking
    return " ".join(parts), (x0, y0, x1, y1), total


if __name__ == "__main__":
    for k in ["serif-heavy", "serif", "kai", "playfair-black", "bodoni", "inter"]:
        try:
            d, bb, adv = glyph("元", k, wght=900 if k in ("serif", "bodoni") else None)
            print(f"{k:16s} 元 bbox={tuple(round(v) for v in bb)} adv={adv:.0f} len(d)={len(d)}")
        except Exception as e:
            print(k, "ERR", e)
