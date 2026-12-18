#!/usr/bin/env python3
"""Independent PIL verification of Glitch 2: Fried Rice title single line + pill clearance.

Detects:
 - title glyph rows (heading_red #6B1410 on amber band #F7C580): one contiguous line
 - title glyph bbox (single line height ~60-90px view, glyph rows contiguous)
 - the Hangul part is unbroken on the line (no glyph gaps splitting the string)
 - price pill red #B3231A + cream/white '₱100 each' text present
 - pill bottom edge vs first title glyph row -> pixel clearance

Usage: uv run --with pillow python qa/analysis-v112/title_analyze.py <menu-fried-rice.png>
"""
import sys
from PIL import Image

TITLE = (0x6B, 0x14, 0x10)   # heading_red
TITLE_DEEP = (0x5E, 0x0D, 0x0A)  # heading_red_deep (also AA)
RED_PILL = (0xB3, 0x23, 0x1A)  # ribbon_red pill fill
WHITE = (255, 255, 255)      # pill text '₱100 each'
AMBER_BAND = (0xF7, 0xC5, 0x80)  # amber_band


def near(c, t, tol):
    return all(abs(c[i] - t[i]) <= tol for i in range(3))


def is_title(c):
    return near(c, TITLE, 40) or near(c, TITLE_DEEP, 40)


def is_pill(c):
    return near(c, RED_PILL, 40)


def analyze(path):
    im = Image.open(path).convert('RGB')
    W, H = im.size
    px = im.load()
    print(f"== {path} ({W}x{H}) ==")

    # find pill red bbox (whole image scan, expect top-right of fried-rice card)
    pill_pts = [(x, y) for y in range(0, H) for x in range(0, W) if is_pill(px[x, y])]
    if pill_pts:
        pxs = [p[0] for p in pill_pts]; pys = [p[1] for p in pill_pts]
        print(f"pill red bbox=[{min(pxs)},{min(pys)}][{max(pxs)},{max(pys)}] w={max(pxs)-min(pxs)+1} h={max(pys)-min(pys)+1}")
        pill_bottom = max(pys)
        # white text inside pill
        white = sum(1 for y in range(min(pys), max(pys) + 1) for x in range(min(pxs), max(pxs) + 1)
                    if near(px[x, y], WHITE, 30))
        print(f"pill white text pixels={white} (expect >50 for '₱100 each')")
    else:
        print("pill red: none detected")
        pill_bottom = None

    # title glyph rows: heading_red glyph pixels; scan full image, then cluster rows
    glyph_rows = {}
    for y in range(0, H):
        cnt = sum(1 for x in range(0, W) if is_title(px[x, y]))
        if cnt > 4:
            glyph_rows[y] = cnt
    ys = sorted(glyph_rows)
    if not ys:
        print("title glyph: none detected")
        return
    # cluster contiguous rows into bands
    bands = []
    cur = [ys[0]]
    for y in ys[1:]:
        if y - cur[-1] <= 3:
            cur.append(y)
        else:
            bands.append(cur)
            cur = [y]
    bands.append(cur)
    print(f"title glyph row bands: {[(b[0], b[-1], len(b)) for b in bands]}")
    print(f"number of glyph bands = {len(bands)} (1 = single contiguous line)")

    # glyph x-extent per band (to check Hangul unbroken: no large horizontal gap)
    for i, b in enumerate(bands):
        xs = [x for y in b for x in range(0, W) if is_title(px[x, y])]
        if xs:
            # find gaps in sorted unique x within band
            ux = sorted(set(xs))
            gaps = [(ux[j], ux[j + 1]) for j in range(len(ux) - 1) if ux[j + 1] - ux[j] > 40]
            print(f"  band {i}: x=[{min(ux)},{max(ux)}] w={max(ux)-min(ux)+1} gaps>40px={gaps}")

    first = bands[0][0]
    last = bands[-1][-1]
    print(f"title glyph vertical extent: y {first}..{last} height={last-first+1}px")
    if pill_bottom is not None:
        print(f"pill bottom={pill_bottom}; first title glyph row={first}; clearance={first - pill_bottom}px")


if __name__ == '__main__':
    analyze(sys.argv[1])
