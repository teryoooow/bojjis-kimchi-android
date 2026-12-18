#!/usr/bin/env python3
"""Independent PIL verification of Glitch 3: centred Menu header.

Checks horizontal centre of: txt_brand glyph pixels, OUR MENU row (chili+heading+hangul),
and the brand emblem — all should be ~540px (+/-15) on a 1080-wide screen.
Also confirms taglines (ink_soft #3A322E text) present on left and right halves.

Usage: uv run --with pillow python qa/analysis-v112/header_analyze.py <menu_top.png>
"""
import sys
from PIL import Image

HEADING = (0x6B, 0x14, 0x10)   # heading_red (txt_brand)
HEADING_DEEP = (0x5E, 0x0D, 0x0A)  # heading_red_deep (OUR MENU)
INK_SOFT = (0x3A, 0x32, 0x2E)  # taglines
AMBER = (0xE3, 0xA2, 0x4A)
CREAM = (0xFB, 0xF4, 0xE8)
EMBLEM_INK = (0x24, 0x1F, 0x1D)  # ink ring


def near(c, t, tol):
    return all(abs(c[i] - t[i]) <= tol for i in range(3))


def bbox_center_x(xs):
    if not xs:
        return None, 0
    return (min(xs) + max(xs)) / 2, len(xs)


def analyze(path):
    im = Image.open(path).convert('RGB')
    W, H = im.size
    px = im.load()
    print(f"== {path} ({W}x{H}) screen centre x = {W/2} ==")

    # txt_brand: heading_red large glyphs in upper area (y < 500)
    brand = [x for y in range(200, 520) for x in range(0, W)
             if near(px[x, y], HEADING, 40)]
    bxc, bn = bbox_center_x(brand)
    print(f"txt_brand glyph pixels: n={bn} centre_x={bxc:.1f}  (target {W/2})")

    # OUR MENU row: heading_red_deep glyphs in y band below brand
    menu = [x for y in range(520, 720) for x in range(0, W)
            if near(px[x, y], HEADING_DEEP, 40)]
    mxc, mn = bbox_center_x(menu)
    print(f"OUR MENU heading glyph pixels: n={mn} centre_x={mxc:.1f}")

    # taglines: ink_soft text — left half and right half presence
    left_tag = right_tag = 0
    for y in range(200, 520):
        for x in range(0, W):
            if near(px[x, y], INK_SOFT, 35):
                if x < W / 2:
                    left_tag += 1
                else:
                    right_tag += 1
    print(f"tagline ink_soft pixels: left={left_tag} right={right_tag}")

    # emblem: locate circular ink ring in centre (ink #241F1D ring around logo)
    # scan upper area for ink ring pixels, compute centre
    em = [(x, y) for y in range(150, 500) for x in range(250, W - 250)
          if near(px[x, y], EMBLEM_INK, 40)]
    if em:
        exs = [p[0] for p in em]; eys = [p[1] for p in em]
        ecx = (min(exs) + max(exs)) / 2
        ecy = (min(eys) + max(eys)) / 2
        print(f"emblem ink-ring bbox=[{min(exs)},{min(eys)}][{max(exs)},{max(eys)}] centre=({ecx:.1f},{ecy:.1f})")
    else:
        print("emblem ink ring: none detected")


if __name__ == '__main__':
    analyze(sys.argv[1])
