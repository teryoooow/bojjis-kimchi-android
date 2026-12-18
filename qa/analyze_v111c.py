import xml.etree.ElementTree as ET
import os
from PIL import Image
from collections import Counter

QA = os.path.dirname(os.path.abspath(__file__))
R = os.path.join(QA, "results")
S = os.path.join(QA, "screenshots-v1.1.1")

def pb(b):
    b = b.replace("][", ",").replace("[", "").replace("]", "")
    return tuple(map(int, b.split(",")))

def load(name):
    return Image.open(os.path.join(S, name)).convert("RGB")

def hxs(px):
    return "#%02X%02X%02X" % px

def share(im, box, hexes, tol=28):
    tgt = [tuple(int(h[i:i+2],16) for i in (0,2,4)) for h in hexes]
    tot=0; hit=0
    for p in im.crop(box).getdata():
        tot+=1
        for t in tgt:
            if sum((p[i]-t[i])**2 for i in range(3)) <= tol*tol:
                hit+=1; break
    return 100.0*hit/tot if tot else 0.0

tabs = [("Menu","01-menu-top.png","ui-v1.1.1-menu-top.xml"),
        ("Order","03-order-extras-qty-unscrolled.png","ui-v1.1.1-order-extras.xml"),
        ("Contact","05-contact.png","ui-v1.1.1-contact.xml")]
for label, png, xmln in tabs:
    im = load(png)
    root = ET.parse(os.path.join(R, xmln)).getroot()
    for n in root.iter("node"):
        rid = n.get("resource-id","")
        txt = n.get("text","")
        if rid.endswith("large_label_view") and txt:
            b = pb(n.get("bounds"))
            amb = share(im, b, ["E3A24A"], tol=28)
            cream = share(im, b, ["FBF4E8","FFF7EC"], tol=28)
            print(f"  [{label}] ACTIVE label '{txt}' {b}: amber={amb:.1f}% cream={cream:.1f}%")
        elif rid.endswith("small_label_view") and txt:
            b = pb(n.get("bounds"))
            amb = share(im, b, ["E3A24A"], tol=28)
            cream = share(im, b, ["FBF4E8","FFF7EC"], tol=28)
            print(f"  [{label}] inactive label '{txt}' {b}: amber={amb:.1f}% cream={cream:.1f}%")
print("DONE")
