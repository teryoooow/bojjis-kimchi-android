#!/usr/bin/env python3
"""Independent PIL verification of Glitch 1 (active-nav icon visibility).

Nav bar geometry (from bg_bottom_nav.xml + Material3 indicator):
 - 2dp amber "gold top rule" full-width at y~1984 (excluded from pill detection)
 - dark crimson #65100D body
 - active indicator pill = amber #E3A24A rounded rect centred in the active cell (y~2014-2103)
 - checked icon glyph = menu_red_bar #65100D (dark) drawn ON the amber pill
 - inactive icon glyph = cream #FBF4E8 on the dark body
 - label: active = amber, inactive = cream (y~2135-2170)

Usage: uv run --with pillow python qa/analysis-v112/nav_analyze.py <png> <active_cell>
"""
import sys
from PIL import Image

AMBER = (0xE3, 0xA2, 0x4A)
CREAM = (0xFB, 0xF4, 0xE8)
DARK = (0x65, 0x10, 0x0D)  # menu_red_bar (icon checked + nav body)


def near(c, t, tol):
    return all(abs(c[i] - t[i]) <= tol for i in range(3))


def is_dark(c):
    return near(c, DARK, 35)


def is_cream(c):
    return near(c, CREAM, 30)


def is_amber(c):
    return near(c, AMBER, 22)


CELLS = {'nav_menu': (0, 360), 'nav_order': (360, 720), 'nav_contact': (720, 1080)}


def analyze(path, active):
    im = Image.open(path).convert('RGB')
    W, H = im.size
    px = im.load()
    print(f"== {path} ({W}x{H}) active={active} ==")
    # locate amber top rule row (full-width) to know where body starts
    fullwidth_rows = []
    for y in range(1970, 2010):
        cnt = sum(1 for x in range(0, W, 4) if is_amber(px[x, y]))
        if cnt > W // 4 - 20:  # ~full width
            fullwidth_rows.append(y)
    rule = (min(fullwidth_rows), max(fullwidth_rows)) if fullwidth_rows else None
    print(f"amber top rule rows: {rule}")

    for name, (x0, x1) in CELLS.items():
        # pill = dense amber region below the top rule
        rows = {}
        for y in range(2000, 2120):
            xs = [x for x in range(x0, x1) if is_amber(px[x, y])]
            if len(xs) > 30:
                rows[y] = xs
        if rows:
            py0, py1 = min(rows), max(rows)
            allx = [x for y in rows for x in rows[y]]
            px0, px1 = min(allx), max(allx)
            pill = (px0, py0, px1, py1)
        else:
            pill = None

        if pill:
            bx0, by0, bx1, by1 = pill
            # count inside pill (inset 1px to avoid edge AA)
            dark = cream = amber = other = tot = 0
            for y in range(by0 + 1, by1):
                for x in range(bx0 + 1, bx1):
                    c = px[x, y]
                    tot += 1
                    if is_dark(c):
                        dark += 1
                    elif is_cream(c):
                        cream += 1
                    elif is_amber(c):
                        amber += 1
                    else:
                        other += 1
            # dark glyph bbox inside pill + margins
            dpts = [(x, y) for y in range(by0, by1 + 1) for x in range(bx0, bx1 + 1) if is_dark(px[x, y])]
            if dpts:
                dxs = [p[0] for p in dpts]; dys = [p[1] for p in dpts]
                m = (min(dxs) - bx0, bx1 - max(dxs), min(dys) - by0, by1 - max(dys))
            else:
                m = None
            print(f"{name}: PILL=[{bx0},{by0}][{bx1},{by1}] w={bx1-bx0+1} h={by1-by0+1}")
            print(f"    inside: dark_icon={dark} cream={cream} amber_bg={amber} other={other} tot={tot} -> dark ratio={dark/tot:.3f}")
            print(f"    dark glyph bbox margins L/R/T/B={m}  (all>0 => icon fully inside pill)")
        else:
            print(f"{name}: no pill (inactive)")
            # inactive icon: cream glyph in icon zone
            cream = dark = 0
            for y in range(2014, 2104):
                for x in range(x0 + 70, x1 - 70):
                    c = px[x, y]
                    if is_cream(c):
                        cream += 1
                    elif is_dark(c):
                        dark += 1
            print(f"    inactive icon zone y2014-2104: cream={cream} dark_bg={dark}")

        # label band (below pill, above bar bottom ~2205)
        lab_amber = lab_cream = 0
        for y in range(2130, 2190):
            for x in range(x0 + 30, x1 - 30):
                c = px[x, y]
                if is_amber(c):
                    lab_amber += 1
                elif is_cream(c):
                    lab_cream += 1
        verdict = 'ACTIVE(amber)' if lab_amber > lab_cream else ('inactive(cream)' if lab_cream > 0 else '?')
        print(f"    label band y2130-2190: amber={lab_amber} cream={lab_cream} -> {verdict}")


if __name__ == '__main__':
    analyze(sys.argv[1], sys.argv[2] if len(sys.argv) > 2 else '?')
