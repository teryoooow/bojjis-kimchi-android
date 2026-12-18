import sys, hashlib
from PIL import Image
from collections import Counter

def rgb_hist(path, box=None):
    im = Image.open(path).convert('RGB')
    if box:
        im = im.crop(box)
    c = Counter(im.getdata())
    return im.size, c

if __name__ == '__main__':
    for f in sys.argv[1:]:
        im = Image.open(f).convert('RGB')
        h = hashlib.md5(im.tobytes()).hexdigest()[:12]
        print(f, im.size, h)
