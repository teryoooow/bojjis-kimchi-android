#!/usr/bin/env python3
"""Glitch 2 verification using hierarchy bounds + pixel analysis within them.

Usage: uv run --with pillow python qa/analysis-v112/title_check2.py <png> <ui.xml>
Reads txt_rice_title and txt_rice_price bounds from the hierarchy XML, then:
 - confirms title text == 'Fried Rice Kimchi (김치볶음밥)'
 - title bounds single line (height), glyph rows = ONE contiguous band
 - Hangul part unbroken (no >40px gap inside the glyph band)
 - title bounds do NOT intersect price a11y bounds
 - pill red (#B3231A) + white text present in price bounds
 - pill bottom vs first title glyph row -> clearance px
"""
import re
import sys
import xml.etree.ElementTree as ET

from PIL import Image

TITLE = (0x6B, 0x14, 0x10)   # heading_red
TITLE_DEEP = (0x5E, 0x0D, 0x0A)
RED_PILL = (0xB3, 0x23, 0x1A)  # ribbon_red
WHITE = (255, 255, 255)
AMBER_BAND = (0xF7, 0xC5, 0x80)


def near(c, t, tol):
    return all(abs(c[i] - t[i]) <= tol for i in range(3))


def is_title(c):
    return near(c, TITLE, 22) or near(c, TITLE_DEEP, 22)


def bounds_of(n):
    m = re.findall(r'-?\d+', n.get('bounds', ''))
    return tuple(map(int, m))


def get_bounds(xml, rid):
    root = ET.parse(xml).getroot()
    for n in root.iter('node'):
        if n.get('resource-id', '').endswith(rid):
            return bounds_of(n), n.get('text', '')
    return None, None


def main():
    png, xml = sys.argv[1], sys.argv[2]
    (tx1, ty1, tx2, ty2), title_text = get_bounds(xml, 'txt_rice_title')
    (px1, py1, px2, py2), price_text = get_bounds(xml, 'txt_rice_price')
    print(f"txt_rice_title text={title_text!r}")
    print(f"txt_rice_title bounds=[{tx1},{ty1}][{tx2},{ty2}] w={tx2-tx1} h={ty2-ty1}px ({ (ty2-ty1)/2.8125:.1f}dp)")
    print(f"txt_rice_price  text={price_text!r} bounds=[{px1},{py1}][{px2},{py2}] w={px2-px1} h={py2-py1}px")
    # intersection check
    ix = max(0, min(tx2, px2) - max(tx1, px1))
    iy = max(0, min(ty2, py2) - max(ty1, py1))
    print(f"title/price a11y bounds intersection: {ix}x{iy} -> {'INTERSECT (FAIL)' if ix > 2 and iy > 2 else 'no intersect (PASS)'}")

    im = Image.open(png).convert('RGB')
    px = im.load()

    # title glyph rows within title bounds
    glyph_rows = []
    for y in range(ty1, ty2 + 1):
        cnt = sum(1 for x in range(tx1, tx2 + 1) if is_title(px[x, y]))
        if cnt > 2:
            glyph_rows.append(y)
    if glyph_rows:
        bands = []
        cur = [glyph_rows[0]]
        for y in glyph_rows[1:]:
            if y - cur[-1] <= 3:
                cur.append(y)
            else:
                bands.append(cur); cur = [y]
        bands.append(cur)
        print(f"title glyph row bands: {[(b[0], b[-1], len(b)) for b in bands]}  -> {'SINGLE LINE' if len(bands) == 1 else 'MULTI-LINE (FAIL)'}")
        b0 = bands[0]
        xs = [x for y in b0 for x in range(tx1, tx2 + 1) if is_title(px[x, y])]
        if xs:
            gx0, gx1 = min(xs), max(xs)
            print(f"title glyph x-extent: [{gx0},{gx1}] w={gx1-gx0+1} of {tx2-tx1} available; slack={tx2-tx1-(gx1-gx0+1)}px")
            # gaps inside band (Hangul unbroken check)
            ux = sorted(set(xs))
            gaps = [(ux[j], ux[j+1]) for j in range(len(ux)-1) if ux[j+1]-ux[j] > 40]
            print(f"glyph gaps >40px inside line: {gaps}  -> {'Hangul unbroken (no wrap gap)' if not gaps else 'large gap present (check)'}")
        first_glyph = bands[0][0]
    else:
        print("no title glyph pixels detected in title bounds")
        first_glyph = None

    # pill red + white text within price bounds
    red = white = 0
    for y in range(py1, py2 + 1):
        for x in range(px1, px2 + 1):
            c = px[x, y]
            if near(c, RED_PILL, 40):
                red += 1
            elif near(c, WHITE, 30):
                white += 1
    print(f"pill region: red(#B3231A)={red} white_text={white} (expect red>100, white>50)")

    if first_glyph is not None:
        print(f"pill bottom={py2}; first title glyph row={first_glyph}; clearance={first_glyph - py2}px ({ (first_glyph-py2)/2.8125:.1f}dp)")


if __name__ == '__main__':
    main()
