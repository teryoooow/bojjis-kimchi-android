#!/usr/bin/env python3
"""Hierarchy (uiautomator XML) inspection for v1.1.2 QA.
Prints bounds/text/selected for the resource-ids we care about.
Usage: uv run --with pillow python qa/analysis-v112/hier.py <ui.xml> [id1 id2 ...]
If no ids given, prints all nodes whose resource-id matches a keyword set.
"""
import re
import sys
import xml.etree.ElementTree as ET

KEYWORDS = ['txt_brand', 'txt_menu_heading', 'txt_menu_hangul', 'img_logo', 'txt_tagline',
            'txt_rice_title', 'txt_rice_price', 'card_rice', 'nav_menu', 'nav_order',
            'nav_contact', 'txt_summary_total', 'link_', 'section_order', 'summary',
            'chip_dish', 'chip_extra', 'btn_qty']


def b(n):
    s = n.get('bounds', '')
    m = re.findall(r'-?\d+', s)
    return tuple(map(int, m)) if m else None


def main():
    p = sys.argv[1]
    filter_ids = sys.argv[2:] if len(sys.argv) > 2 else None
    root = ET.parse(p).getroot()
    parent = {c: par for par in root.iter() for c in par}
    for n in root.iter('node'):
        rid = n.get('resource-id', '')
        short = rid.split('/')[-1] if rid else ''
        sel = n.get('selected', '')
        match = filter_ids and any(f in short for f in filter_ids)
        if filter_ids:
            if not match:
                continue
        else:
            if not any(k in short for k in KEYWORDS):
                continue
        bb = b(n)
        bx = f"[{bb[0]},{bb[1]}][{bb[2]},{bb[3]}] w={bb[2]-bb[0]} h={bb[3]-bb[1]} cx={(bb[0]+bb[2])/2:.1f}" if bb else "?"
        extra = f" selected={sel}" if sel == 'true' else ""
        print(f"{short:20s} text={n.get('text','')!r:48s} {bx}{extra}")
        if short in ('txt_brand', 'txt_menu_heading', 'txt_rice_title', 'txt_rice_price'):
            par = parent.get(n)
            if par is not None:
                pb = b(par)
                print(f"   ^parent {par.get('resource-id','').split('/')[-1]} {par.get('class','').split('.')[-1]} bounds={pb}")


if __name__ == '__main__':
    main()
