import xml.etree.ElementTree as ET
import sys

DENSITY = 2.8125  # 450/160
MIN_DP = 48.0
MIN_PX = MIN_DP * DENSITY

def parse_bounds(b):
    b = b.replace('][',',').replace('[','').replace(']','')
    return tuple(map(int, b.split(',')))

def analyze(path):
    print(f'==== {path.split("/")[-1]} ====')
    tree = ET.parse(path)
    texts = []      # (id, text, bounds) for visible text nodes
    interactive = []  # (id, bounds)
    allnodes = []
    for n in tree.iter('node'):
        rid = n.get('resource-id','').split('/')[-1]
        cls = n.get('class','')
        txt = n.get('text','')
        b = n.get('bounds','')
        if not b: continue
        x1,y1,x2,y2 = parse_bounds(b)
        allnodes.append((rid, cls, txt, (x1,y1,x2,y2)))
        # interactive ids
        if any(k in rid for k in ('nav_','chip_','btn_','link_')):
            interactive.append((rid,(x1,y1,x2,y2)))
        if txt and txt.strip():
            texts.append((rid, txt.strip(), (x1,y1,x2,y2)))

    # (a) touch target check
    print('  -- touch targets (<48dp=%.0fpx flagged) --' % MIN_PX)
    bad = 0
    for rid,(x1,y1,x2,y2) in sorted(interactive, key=lambda z:z[0]):
        w,h = x2-x1, y2-y1
        flag = ' <-- SMALL' if (w < MIN_PX or h < MIN_PX) else ''
        if flag: bad += 1
        print(f'    {rid:24s} {w}x{h}px ({w/DENSITY:.0f}x{h/DENSITY:.0f}dp){flag}')
    if bad==0: print('    (all interactive targets >= 48dp)')

    # (b) text off-screen / clipped by bars
    print('  -- text bounds vs viewport (0..1080, 89..1980 content) --')
    clipped = 0
    for rid,txt,(x1,y1,x2,y2) in texts:
        issues = []
        if y2 > 1980: issues.append(f'bottom y2={y2} behind nav(1980)')
        if y1 < 89: issues.append(f'top y1={y1} under status bar(89)')
        if x2 > 1080: issues.append(f'right x2={x2} offscreen')
        if x1 < 0: issues.append(f'left x1={x1} offscreen')
        if issues:
            clipped += 1
            print(f'    {rid or "-":22s} "{txt[:36]}" {x1},{y1},{x2},{y2} :: {"; ".join(issues)}')
    if clipped==0: print('    (no text clipped by bars / offscreen)')

    # (c) pairwise text overlap (ignore identical bounds = same node aliases)
    print('  -- text/text overlap --')
    ov = 0
    for i in range(len(texts)):
        r1 = texts[i]
        for j in range(i+1, len(texts)):
            r2 = texts[j]
            a1,b1,c1,d1 = r1[2]; a2,b2,c2,d2 = r2[2]
            ix = max(0, min(c1,c2)-max(a1,a2)); iy = max(0, min(d1,d2)-max(b1,b2))
            if ix > 4 and iy > 4:
                ov += 1
                print(f'    OVERLAP "{r1[1][:24]}" {r1[2]}  <->  "{r2[1][:24]}" {r2[2]}  (int {ix}x{iy})')
    if ov==0: print('    (no text/text overlaps)')

    # (d) text node exceeds parent bounds
    print('  -- text exceeding parent bounds --')
    parent = {}
    for rid,cls,txt,(x1,y1,x2,y2) in allnodes:
        pass
    # build parent map via tree walk
    ex = 0
    for n in tree.iter('node'):
        txt = n.get('text','')
        if not txt.strip(): continue
        nb = parse_bounds(n.get('bounds'))
        p = n
        # find nearest ancestor with bounds
        anc = None
        # simple: climb
        stack = [tree.getroot()]
        # do a recursive walk instead
    print('    (parent-exceed check via recursive walk)')
    def walk(node, pbox):
        nonlocal ex
        b = node.get('bounds')
        txt = node.get('text','')
        nb = parse_bounds(b) if b else None
        if nb and pbox:
            px1,py1,px2,py2 = pbox
            x1,y1,x2,y2 = nb
            if txt.strip() and (x1 < px1-2 or y1 < py1-2 or x2 > px2+2 or y2 > py2+2):
                # only flag if the text node is a leaf TextView (no child text)
                children = list(node)
                if not any(c.get('text','').strip() for c in children):
                    ex += 1
                    print(f'    TEXT EXCEEDS PARENT: "{txt[:36]}" node {x1},{y1},{x2},{y2} parent {px1},{py1},{px2},{py2}')
        for c in node:
            walk(c, nb if nb else pbox)
    walk(tree.getroot(), None)
    if ex==0: print('    (no text exceeds parent bounds)')

for p in sys.argv[1:]:
    analyze(p)
    print()
