import sys
from PIL import Image
from collections import Counter

SPEC = {
 'crimson':'9E241C','crimson_mid':'B83222','crimson_deep':'8C1F18',
 'menu_red_bar':'65100D','heading_red':'6B1410','heading_red_deep':'5E0D0A',
 'ribbon_red':'B3231A','amber':'E3A24A','wheat_band':'F5DAAB',
 'orange_band':'E17A1D','wheat_band_low':'F5D9AA','amber_band':'F7C580',
 'sheet_cream':'FBF8EC','card_cream':'FBF6EA','ticket_cream':'F7E8C7',
 'tin_white':'FFF7EC','ink':'241F1D','egg':'F4E39B','odeng':'A8D5C5',
 'tteok':'F5C2CE','sausage':'D9CEF0','outer_bg_top':'98281D',
 'outer_bg_bottom':'66110E',
}
SPEC_RGB = {k: tuple(int(h[i:i+2],16) for i in (0,2,4)) for k,h in SPEC.items()}

def nearest(px):
    best, bd = None, 1e9
    for k, v in SPEC_RGB.items():
        d = sum((px[i]-v[i])**2 for i in range(3))
        if d < bd:
            bd, best = d, k
    return best, int(bd**0.5)

def colormap(path, step=30):
    im = Image.open(path).convert('RGB')
    W, H = im.size
    px = im.load()
    rows = []
    for y in range(0, H, step):
        line = []
        for x in range(0, W, step):
            n, d = nearest(px[x,y])
            line.append((n[:4] if d <= 45 else '.') )
        rows.append((y, line))
    return W, H, rows

if __name__ == '__main__':
    for p in sys.argv[1:]:
        W,H,rows = colormap(p)
        print(f'==== {p} ({W}x{H}) step=30 ====')
        for y, line in rows:
            print(f'{y:5d} ' + ' '.join(line))
