import xml.etree.ElementTree as ET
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

def load(path):
    return Image.open(path).convert('RGB')

def dom(im, box):
    x1,y1,x2,y2 = box
    c = Counter()
    for p in im.crop(box).getdata():
        c[p]+=1
    px,n = c.most_common(1)[0]
    tok,d = nearest(px)
    return px, n, tok, d

def share(im, box, hexes, tol=28):
    x1,y1,x2,y2 = box
    tgt = [tuple(int(h[i:i+2],16) for i in (0,2,4)) for h in hexes]
    tot=0; hit=0
    for p in im.crop(box).getdata():
        tot+=1
        for t in tgt:
            if sum((p[i]-t[i])**2 for i in range(3)) <= tol*tol:
                hit+=1; break
    return 100.0*hit/tot if tot else 0.0

def glob_share(im, hexes, tol=28):
    tgt = [tuple(int(h[i:i+2],16) for i in (0,2,4)) for h in hexes]
    tot=0; hit=0
    for p in im.getdata():
        tot+=1
        for t in tgt:
            if sum((p[i]-t[i])**2 for i in range(3)) <= tol*tol:
                hit+=1; break
    return 100.0*hit/tot if tot else 0.0

def hx(px):
    return '#%02X%02X%02X' % px

def tile_bounds(xmlpath):
    t = ET.parse(xmlpath)
    out = {}
    for n in t.iter('node'):
        rid = n.get('resource-id','').split('/')[-1]
        if rid.startswith('topping_'):
            b = n.get('bounds','').replace('][',',').replace('[','').replace(']','')
            x1,y1,x2,y2 = map(int, b.split(','))
            out[rid] = (x1,y1,x2,y2)
    return out

def chip_bounds(xmlpath):
    t = ET.parse(xmlpath)
    out = {}
    for n in t.iter('node'):
        rid = n.get('resource-id','').split('/')[-1]
        if rid.startswith('chip_'):
            b = n.get('bounds','').replace('][',',').replace('[','').replace(']','')
            x1,y1,x2,y2 = map(int, b.split(','))
            out[rid] = (x1,y1,x2,y2)
    return out

S = 'screenshots-v1.1/'
R = 'results/'

def check(im, box, expect, label):
    """expect: single hex or list of hexes."""
    hexes = expect if isinstance(expect, list) else [expect]
    dpx,dn,dtok,dd = dom(im, box)
    sh = share(im, box, hexes)
    tokname = expect[0] if isinstance(expect,list) else expect
    # find spec name
    names = [k for k,v in SPEC.items() if SPEC_RGB[k]==tuple(int(expect[0][i:i+2],16) for i in (0,2,4))] if not isinstance(expect,list) else []
    print(f'  [{label}] dom={hx(dpx)} ({dn}px, {dtok} d={dd}) | match[{len(hexes)} tok tol28]={sh:.1f}%')

print('########## 01-menu-top ##########')
im = load(S+'01-menu-top.png')
check(im,(0,0,1080,89),['65100D'],'status bar dark crimson')
check(im,(0,100,40,140),['98281D','9E241C'],'outer bg top gradient')
check(im,(0,1000,40,1040),['9E241C','8C1F18','98281D'],'outer bg mid crimson')
check(im,(0,1900,40,1940),['66110E','65100D','6B1410'],'outer bg bottom')
check(im,(200,728,880,752),['FBF8EC'],'sheet cream (clean strip)')
check(im,(200,640,570,700),['5E0D0A','6B1410'],'OUR MENU heading deep red text')
check(im,(80,650,170,715),['B3231A','9E241C','8C1F18'],'left chili red pixels')
check(im,(90,240,400,250),['E3A24A'],'tagline amber rule (left)')
check(im,(690,240,990,250),['E3A24A'],'tagline amber rule (right)')
check(im,(200,800,400,860),['F5DAAB'],'kimchi wheat title band')
check(im,(820,1000,960,1040),['E17A1D'],'kimchi orange band (right)')
check(im,(500,1420,760,1460),['E17A1D'],'kimchi orange band (below photo)')
check(im,(100,970,450,1020),['B3231A'],'kimchi BEST SELLER ribbon')
check(im,(790,860,970,920),['B3231A'],'kimchi price pill P200')
check(im,(200,1600,880,1700),['F5D9AA','F5DAAB'],'kimchi wheat-low desc band')
check(im,(200,690,880,750),['F7C580','E3A24A'],'fried rice amber title band (top edge)')
check(im,(0,1980,1080,2205),['65100D'],'bottom nav bar dark crimson')
check(im,(90,2014,270,2104),['E3A24A'],'nav active indicator (Menu) amber')
check(im,(506,2025,574,2093),['FFF7EC','FBF4E8'],'nav inactive icon (Order) cream')
# ornament presence top-right
orn = share(im,(760,120,1040,330),['E3A24A','E17A1D','F7C580','B83222'],tol=45)
print(f'  [ornament top-right amber/orange blend] share(tol45)={orn:.2f}%')
print(f'  [global sheet_cream share] {glob_share(im,["FBF8EC","FBF6EA"]):.1f}%')
print(f'  [global outer crimson share] {glob_share(im,["9E241C","98281D","8C1F18"]):.1f}%')

print()
print('########## 02-menu-kimchi-card ##########')
im2 = load(S+'02-menu-kimchi-card.png')
check(im2,(150,480,300,600),['F5DAAB'],'kimchi wheat title band')
check(im2,(820,700,960,800),['E17A1D'],'kimchi orange band')
check(im2,(100,660,450,740),['B3231A'],'BEST SELLER ribbon')
check(im2,(780,560,970,650),['B3231A'],'price pill')
check(im2,(200,1300,880,1450),['F5D9AA','F5DAAB'],'wheat-low desc band')

print()
print('########## 03-menu-fried-rice ##########')
im3 = load(S+'03-menu-fried-rice.png')
check(im3,(100,700,180,840),['F7C580'],'fried rice amber title band')
check(im3,(780,680,990,750),['B3231A'],'rice price pill 100 each')
check(im3,(700,1022,950,1066),['FBF6EA','FBF8EC'],'fried rice card cream body')
tb = tile_bounds(R+'ui-v1.1-menu-fried-rice.xml')
for k in ['topping_egg','topping_odeng','topping_tteok','topping_sausage']:
    if k in tb:
        x1,y1,x2,y2 = tb[k]
        exp = {'topping_egg':['F4E39B'],'topping_odeng':['A8D5C5'],
               'topping_tteok':['F5C2CE'],'topping_sausage':['D9CEF0']}[k]
        check(im3,(x1+150,y1+12,x2-12,y1+60),exp,k+' pastel tile')
print('  tile bounds:', tb)

print()
print('########## 04-menu-callout ##########')
im4 = load(S+'04-menu-callout.png')
check(im4,(190,1535,860,1578),['F7E8C7'],'ticket cream fill (callout)')
check(im4,(120,1520,160,1590),['5E0D0A','6B1410','241F1D'],'+ mark deep crimson (left)')
check(im4,(920,1520,960,1590),['5E0D0A','6B1410','241F1D'],'+ mark deep crimson (right)')
# dark crimson outline: sample the ticket border (top edge)
check(im4,(177,1530,903,1536),['5E0D0A','65100D','241F1D'],'ticket outline top edge dark crimson')
check(im4,(200,1650,900,1700),['65100D'],'footer strip dark crimson')
check(im4,(140,1750,430,1820),['FFF7EC','FBF4E8'],'footer cream text (facebook)')

print()
print('########## 05-order-default ##########')
im5 = load(S+'05-order-default.png')
check(im5,(200,190,600,260),['5E0D0A','6B1410'],'Quick Order title deep crimson')
cb = chip_bounds(R+'ui-v1.1-order.xml')
print('  chips:', cb)
if 'chip_dish_kimchi' in cb:
    x1,y1,x2,y2 = cb['chip_dish_kimchi']
    check(im5,(x1+10,y1+10,x2-10,y2-10),['9E241C','B83222','B3231A'],'selected dish chip crimson bg')
if 'chip_dish_egg' in cb:
    x1,y1,x2,y2 = cb['chip_dish_egg']
    check(im5,(x1+10,y1+10,x2-10,y2-10),['FBF8EC','FBF6EA','FFF7EC'],'unselected dish chip cream bg')
if 'chip_extra_egg' in cb:
    x1,y1,x2,y2 = cb['chip_extra_egg']
    check(im5,(x1+8,y1+8,x2-8,y2-8),['FBF8EC','FBF6EA','FFF7EC'],'unselected extra chip cream bg')
check(im5,(200,1820,500,1960),['F7E8C7'],'summary box ticket cream')
check(im5,(450,2014,630,2104),['E3A24A'],'nav active indicator (Order) amber')
check(im5,(146,2025,214,2093),['FFF7EC','FBF4E8'],'nav inactive icon (Menu) cream')

print()
print('########## 06-order-extras-qty ##########')
im6 = load(S+'06-order-extras-qty.png')
cb6 = chip_bounds(R+'ui-v1.1-order-extras.xml')
print('  chips:', cb6)
if 'chip_dish_egg' in cb6:
    x1,y1,x2,y2 = cb6['chip_dish_egg']
    check(im6,(x1+10,y1+10,x2-10,y2-10),['9E241C','B83222','B3231A'],'selected dish chip (Egg) crimson bg')
if 'chip_dish_kimchi' in cb6:
    x1,y1,x2,y2 = cb6['chip_dish_kimchi']
    check(im6,(x1+10,y1+10,x2-10,y2-10),['FBF8EC','FBF6EA','FFF7EC'],'unselected dish chip (Kimchi) cream bg')
if 'chip_extra_odeng' in cb6:
    x1,y1,x2,y2 = cb6['chip_extra_odeng']
    check(im6,(x1+8,y1+8,x2-8,y2-8),['A8D5C5'],'checked extra Odeng pastel teal')
if 'chip_extra_tteok' in cb6:
    x1,y1,x2,y2 = cb6['chip_extra_tteok']
    check(im6,(x1+8,y1+8,x2-8,y2-8),['F5C2CE'],'checked extra Tteokbokki pastel pink')
if 'chip_extra_egg' in cb6:
    x1,y1,x2,y2 = cb6['chip_extra_egg']
    check(im6,(x1+8,y1+8,x2-8,y2-8),['FBF8EC','FBF6EA','FFF7EC'],'unchecked extra Egg cream bg')

print()
print('########## 07-contact ##########')
im7 = load(S+'07-contact.png')
check(im7,(200,410,500,590),['65100D'],'channel row dark crimson (facebook)')
check(im7,(200,640,500,820),['65100D'],'channel row dark crimson (messenger)')
check(im7,(200,870,500,1040),['65100D'],'channel row dark crimson (sms)')
check(im7,(300,450,900,510),['FFF7EC','FBF4E8'],'channel title cream text')
check(im7,(810,2014,990,2104),['E3A24A'],'nav active indicator (Contact) amber')
check(im7,(146,2025,214,2093),['FFF7EC','FBF4E8'],'nav inactive icon (Menu) cream')
check(im7,(40,1150,1040,1194),['FBF8EC','FBF6EA'],'footer area (sheet cream behind text)')
