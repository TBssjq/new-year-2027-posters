# -*- coding: utf-8 -*-
"""一键构建：生成全部海报的 SVG / HTML → 无头 Edge 精确截图 → 300dpi 导出。

用法：
    python build.py            # 全部
    python build.py 01 05      # 指定编号
"""
import importlib
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
OUT = os.path.join(HERE, "out")

ALL = ["b%02d" % i for i in range(1, 13)]


def ensure_out():
    """建好输出目录骨架（全新克隆的包里没有 out/）。"""
    for sub in ("svg", "html", "png", "jpg", "vendor"):
        os.makedirs(os.path.join(OUT, sub), exist_ok=True)


def main():
    ensure_out()
    want = sys.argv[1:]
    mods = [m for m in ALL if not want or any(m.endswith(w) for w in want)]
    for m in mods:
        try:
            mod = importlib.import_module("posters." + m)
            mod.build()
        except Exception as e:
            import traceback
            print("!! BUILD FAIL", m, e)
            traceback.print_exc()


if __name__ == "__main__":
    main()
