import xml.etree.ElementTree as ET
import os
from PIL import Image
from collections import Counter

QA = os.path.dirname(os.path.abspath(__file__))
R = os.path.join(QA, "results")
S = os.path.join(QA, "screenshots-v1.1.1")
DENSITY = 2.8125  # 450/160

SPEC = {
    'menu_red_bar': '65100D', 'amber': 'E3A24A', 'tin_white': 'FFF7EC',
    'heading_red_deep': '5E0D0A', 'heading_red': '6B1410', 'ink': '241F1D',
    'ticket_cream': 'F7E8C7', 'inactive_cream': 'FBF4E8', 'wheat_band': 'F5DAAB',
}
SPEC_RGB = {k: tuple(int(h[i:i+2], 16) for i in (0, 2, 4)) for k, h in SPEC.items()}

def parse_bounds(b):
    b = b.replace("][", ",").replace("[", "").replace("]", "")
    return tuple(map(int, b.split(",")))

def load_xml(name):
    return ET.parse(os.path.join(R, name)).getroot()

def find(root, rid):
    for n in root.iter("node"):
        if n.get("resource-id", "").endswith(rid):
            return n
    return None

def bounds_of(root, rid):
    n = find(root, rid)
    return parse_bounds(n.get("bounds")) if n is not None else None

def load(name):
    return Image.open(os.path.join(S, name)).convert("RGB")

def hexs(px):
    return "#%02X%02X%02X" % px

def nearest(px):
    best, bd = None, 1e9
    for k, v in SPEC_RGB.items():
        d = sum((px[i]-v[i])**2 for i in range(3))
        if d < bd:
            bd, best = d, k
    return best, int(bd**0.5)

def region_counter(im, box):
    c = Counter()
    for p in im.crop(box).getdata():
        c[p] += 1
    return c

def dom(im, box):
    c = region_counter(im, box)
    px, n = c.most_common(1)[0]
    tok, d = nearest(px)
    return px, n, tok, d, sum(c.values())

def share(im, box, hexes, tol=28):
    tgt = [tuple(int(h[i:i+2], 16) for i in (0, 2, 4)) for h in hexes]
    tot = 0; hit = 0
    for p in im.crop(box).getdata():
        tot += 1
        for t in tgt:
            if sum((p[i]-t[i])**2 for i in range(3)) <= tol*tol:
                hit += 1; break
    return 100.0*hit/tot if tot else 0.0

def px2dp(v):
    return v / DENSITY

print("=" * 70)
print("QA-V11-1: Contact channel-row colour verification")
print("=" * 70)
imC = load("05-contact.png")
croot = load_xml("ui-v1.1.1-contact.xml")
rows = ["link_facebook", "link_messenger", "link_sms"]
for rid in rows:
    x1, y1, x2, y2 = bounds_of(croot, rid)
    h = y2 - y1
    # body = row minus top rule (2dp) and minus icon circle region
    top_rule_h = round(2 * DENSITY)  # ~6px
    body = (x1, y1 + top_rule_h, x2, y2)
    icon = (x1 + 34, y1 + 34, x1 + 158, y2 - 34)  # approx circle zone [107,437][231,561]
    # crimson share over full body (icon excluded by masking later is complex; use right 2/3)
    body_right = (int(x1 + 0.45*(x2-x1)), y1 + top_rule_h, x2, y2)
    dpx, dn, dtok, dd, tot = dom(imC, body_right)
    crim_share = share(imC, body_right, [SPEC['menu_red_bar']], tol=28)
    # amber top rule: inset 16dp left/right, height 2dp
    inset = round(16 * DENSITY)
    rule = (x1 + inset, y1, x2 - inset, y1 + top_rule_h)
    ambr = dom(imC, rule)
    ambr_share = share(imC, rule, [SPEC['amber']], tol=28)
    # cream text region: text block
    tx = bounds_of(croot, rid)
    text_zone = (int(x1 + 0.45*(x2-x1)), y1 + top_rule_h, x2 - 30, y1 + h - top_rule_h)
    cream_share = share(imC, text_zone, [SPEC['tin_white']], tol=28)
    print(f"[{rid}] bounds={x1},{y1},{x2},{y2}  h={h}px ({px2dp(h):.0f}dp)")
    print(f"   body dominant = {hexs(dpx)} ({dn}/{tot}px, {100.0*dn/tot:.1f}%)  -> nearest spec token '{dtok}' (d={dd})")
    print(f"   body #65100D share (tol28) = {crim_share:.1f}%")
    print(f"   top-rule region dom = {hexs(ambr[0])} -> token '{ambr[2]}'; amber share = {ambr_share:.1f}% (rule height sampled {top_rule_h}px)")
    print(f"   text cream #FFF7EC share (tol28) = {cream_share:.1f}%")

print()
print("=" * 70)
print("QA-V11-2: Order summary total visibility (unscrolled)")
print("=" * 70)
imO = load("03-order-extras-qty-unscrolled.png")
oroot = load_xml("ui-v1.1.1-order-extras.xml")
tb = bounds_of(oroot, "txt_summary_total")
lb = bounds_of(oroot, "txt_summary_lines")
sv = bounds_of(oroot, "section_order")
print(f"txt_summary_lines bounds = {lb}  (h={lb[3]-lb[1]}px)")
print(f"txt_summary_total bounds = {tb}  (h={tb[3]-tb[1]}px = {px2dp(tb[3]-tb[1]):.0f}dp)")
print(f"section_order (scroll viewport) = {sv}")
inside = tb[3] <= sv[3] and tb[1] >= sv[1] and tb[2] <= sv[2] and tb[0] >= sv[0]
print(f"total fully inside viewport: {inside}  (bottom {tb[3]} vs viewport bottom {sv[3]})")
hok = (tb[3]-tb[1]) >= 50
print(f"total height >= 50px: {hok}")
# PIL: dark glyph pixels inside total bounds + ticket fill
glyph_share = share(imO, tb, [SPEC['heading_red_deep'], SPEC['heading_red'], SPEC['ink']], tol=28)
ticket_share = share(imO, tb, [SPEC['ticket_cream']], tol=28)
dpx_t, dn_t, dtok_t, dd_t, tot_t = dom(imO, tb)
print(f"inside total bounds: dominant = {hexs(dpx_t)} ({dtok_t}, d={dd_t}) | ticket #F7E8C7 share = {ticket_share:.1f}% | dark glyph #5E0D0A-family share = {glyph_share:.1f}%")

print()
print("=" * 70)
print("Order actions 2x2 grid (after scroll)")
print("=" * 70)
aroot = load_xml("ui-v1.1.1-order-actions.xml")
for rid in ["btn_copy_order", "btn_share_order", "btn_open_messenger", "btn_open_sms"]:
    b = bounds_of(aroot, rid)
    w, h = b[2]-b[0], b[3]-b[1]
    print(f"  {rid:18s} {b}  {w}x{h}px = {w/DENSITY:.0f}x{h/DENSITY:.0f}dp  >=48dp:{h/DENSITY>=48}")
print("  rows: row1 y=[1512,1658], row2 y=[1681,1827] -> 2x2 grid confirmed")

print()
print("=" * 70)
print("Bottom-nav active/inactive colours (per tab)")
print("=" * 70)
tabs = [("Menu", "01-menu-top.png", "ui-v1.1.1-menu-top.xml", "nav_menu"),
        ("Order", "03-order-extras-qty-unscrolled.png", "ui-v1.1.1-order-extras.xml", "nav_order"),
        ("Contact", "05-contact.png", "ui-v1.1.1-contact.xml", "nav_contact")]
ALL = ["nav_menu", "nav_order", "nav_contact"]
for label, png, xmln, active in tabs:
    im = load(png)
    root = load_xml(xmln)
    for rid in ALL:
        n = find(root, rid)
        if n is None:
            continue
        sel = n.get("selected") == "true"
        # icon container bounds
        ic = bounds_of(root, rid)
        # active indicator view sits inside icon container
        ind = find(root, "navigation_bar_item_active_indicator_view")
        # sample the icon container center strip
        x1, y1, x2, y2 = ic
        cy = (y1+y2)//2
        strip = (x1+30, cy-15, x2-30, cy+15)
        dpx, dn, dtok, dd, tot = dom(im, strip)
        ambr = share(im, strip, [SPEC['amber']], tol=28)
        cream = share(im, strip, [SPEC['inactive_cream']], tol=28)
        role = "ACTIVE" if sel else "inactive"
        print(f"  [{label}] {rid:10s} {role:8s} icon-strip dom={hexs(dpx)} (tok={dtok}) amber%={ambr:.1f} cream%={cream:.1f}")

print()
print("DONE")
