import xml.etree.ElementTree as ET
import os
from PIL import Image
from collections import Counter

QA = os.path.dirname(os.path.abspath(__file__))
R = os.path.join(QA, "results")
S = os.path.join(QA, "screenshots-v1.1.1")
DENSITY = 2.8125

SPEC = {
    'menu_red_bar': '65100D', 'amber': 'E3A24A', 'tin_white': 'FFF7EC',
    'heading_red_deep': '5E0D0A', 'heading_red': '6B1410', 'ink': '241F1D',
    'ticket_cream': 'F7E8C7', 'inactive_cream': 'FBF4E8', 'wheat_band': 'F5DAAB',
}

def parse_bounds(b):
    b = b.replace("][", ",").replace("[", "").replace("]", "")
    return tuple(map(int, b.split(",")))

def load_xml(name):
    return ET.parse(os.path.join(R, name)).getroot()

def find_all_text(root):
    out = []
    for n in root.iter("node"):
        t = n.get("text", "")
        if t.strip():
            out.append((t.strip(), parse_bounds(n.get("bounds"))))
    return out

def bounds_of(root, rid):
    for n in root.iter("node"):
        if n.get("resource-id", "").endswith(rid):
            return parse_bounds(n.get("bounds"))
    return None

def load(name):
    return Image.open(os.path.join(S, name)).convert("RGB")

def hxs(px):
    return "#%02X%02X%02X" % px

def share(im, box, hexes, tol=28):
    tgt = [tuple(int(h[i:i+2], 16) for i in (0, 2, 4)) for h in hexes]
    tot = 0; hit = 0
    for p in im.crop(box).getdata():
        tot += 1
        for t in tgt:
            if sum((p[i]-t[i])**2 for i in range(3)) <= tol*tol:
                hit += 1; break
    return 100.0*hit/tot if tot else 0.0

def dom(im, box):
    c = Counter(im.crop(box).getdata())
    px, n = c.most_common(1)[0]
    return px, n, sum(c.values())

print("== Contact title/subtitle text colour ==")
imC = load("05-contact.png")
croot = load_xml("ui-v1.1.1-contact.xml")
for txt, (x1, y1, x2, y2) in find_all_text(croot):
    if txt in ("Facebook", "Messenger", "SMS"):
        # left-aligned glyphs: sample left half of the title TextView
        zone = (x1, y1, min(x2, x1 + 240), y2)
        d, n, tot = dom(imC, zone)
        cream = share(imC, zone, [SPEC['tin_white']], tol=28)
        print(f"  '{txt}' zone {zone}: dom={hxs(d)} cream#FFF7EC share={cream:.1f}% (n={n}/{tot})")
    if txt == "facebook.com/bojikimchi":
        zone = (x1, y1, min(x2, x1 + 300), y2)
        d, n, tot = dom(imC, zone)
        wheat = share(imC, zone, [SPEC['wheat_band']], tol=28)
        print(f"  '{txt}' zone {zone}: dom={hxs(d)} wheat#F5DAAB share={wheat:.1f}%")

print()
print("== Amber top-rule thickness (scan column x=540) ==")
# find contiguous amber run at top of each row
rows = ["link_facebook", "link_messenger", "link_sms"]
for rid in rows:
    x1, y1, x2, y2 = bounds_of(croot, rid)
    col = 540
    runs = []
    in_run = False; start = None
    for y in range(y1, y1 + 40):
        px = imC.getpixel((col, y))
        d = sum((px[i]-tuple(int(SPEC['amber'][j:j+2],16) for j in (0,2,4))[i])**2 for i in range(3)) <= 28*28
        if d and not in_run:
            in_run = True; start = y
        elif not d and in_run:
            in_run = False; runs.append((start, y))
    if in_run:
        runs.append((start, y1+40))
    print(f"  {rid}: amber runs at x=540 -> {runs}  (thickness px -> dp)")

print()
print("== Nav: active indicator amber + inactive icon cream (precise bounds) ==")
tabs = [("Menu", "01-menu-top.png", "ui-v1.1.1-menu-top.xml"),
        ("Order", "03-order-extras-qty-unscrolled.png", "ui-v1.1.1-order-extras.xml"),
        ("Contact", "05-contact.png", "ui-v1.1.1-contact.xml")]
for label, png, xmln in tabs:
    im = load(png)
    root = load_xml(xmln)
    # active indicator view (the amber pill)
    ind_b = bounds_of(root, "navigation_bar_item_active_indicator_view")
    if ind_b:
        d, n, tot = dom(im, ind_b)
        amb = share(im, ind_b, [SPEC['amber']], tol=28)
        print(f"  [{label}] active_indicator {ind_b}: dom={hxs(d)} amber#E3A24A={amb:.1f}%")
    # inactive icons: icon views
    for n in root.iter("node"):
        rid = n.get("resource-id", "")
        if rid.endswith("navigation_bar_item_icon_view"):
            parent_sel = None
            # walk up to nav_* frame
            b = parse_bounds(n.get("bounds"))
            # determine if this icon's nav item is selected by checking ancestor
            print(f"    [{label}] icon_view {b}", end="")
            # find the enclosing nav frame
            anc = None
            for a in root.iter("node"):
                if a.get("resource-id","").endswith(("nav_menu","nav_order","nav_contact")):
                    ab = parse_bounds(a.get("bounds"))
                    if ab[0] <= b[0] and ab[1] <= b[1] and ab[2] >= b[2] and ab[3] >= b[3]:
                        sel = a.get("selected") == "true"
                        anc = (a.get("resource-id","").split("/")[-1], sel)
            cream = share(im, b, [SPEC['inactive_cream'], SPEC['tin_white']], tol=28)
            d, n, tot = dom(im, b)
            tag = "ACTIVE" if (anc and anc[1]) else "inactive"
            print(f"  {tag:8s} ({anc[0] if anc else '?'}) cream={cream:.1f}% dom={hxs(d)}")
print("DONE")
