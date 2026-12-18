import subprocess, sys, time, os, xml.etree.ElementTree as ET

ADB = ["adb", "-s", "R5CX52F15BX"]
PKG = "com.bojjis.kimchi.app"
ACT = "com.bojjis.kimchi.app/.MainActivity"
DEV_UI = "/sdcard/bojji_ui.xml"
QA = os.path.dirname(os.path.abspath(__file__))
RES = os.path.join(QA, "results")
SHOT = os.path.join(QA, "screenshots-v1.1.1")
os.makedirs(RES, exist_ok=True)
os.makedirs(SHOT, exist_ok=True)

def adb(*a, timeout=30):
    r = subprocess.run(ADB + list(a), capture_output=True, text=True, timeout=timeout)
    return r.stdout + r.stderr

def parse_bounds(b):
    b = b.replace("][", ",").replace("[", "").replace("]", "")
    return tuple(map(int, b.split(",")))

def dump(root_name):
    """uiautomator dump -> pull -> return ElementTree root + local path."""
    adb("shell", "uiautomator", "dump", DEV_UI)
    local = os.path.join(RES, root_name)
    adb("pull", DEV_UI, local)
    tree = ET.parse(local)
    return tree.getroot(), local

def find_id(root, rid):
    for n in root.iter("node"):
        if n.get("resource-id", "").endswith(rid):
            return n
    return None

def tap_center(node):
    x1, y1, x2, y2 = parse_bounds(node.get("bounds"))
    cx, cy = (x1 + x2) // 2, (y1 + y2) // 2
    adb("shell", "input", "tap", str(cx), str(cy))
    return cx, cy

def tap_id(root, rid):
    n = find_id(root, rid)
    if n is None:
        raise RuntimeError(f"id {rid} not found")
    return tap_center(n)

def shot(local_name):
    dev = "/sdcard/" + local_name
    adb("shell", "screencap", "-p", dev)
    adb("pull", dev, os.path.join(SHOT, local_name))
    print(f"  screenshot -> {local_name}", flush=True)

def clear_launch():
    adb("shell", "am", "force-stop", PKG)
    adb("shell", "pm", "clear", PKG)
    time.sleep(1)
    adb("shell", "am", "start", "-n", ACT)
    time.sleep(3)

def swipe_up():
    adb("shell", "input", "swipe", "540", "1700", "540", "650", "400")
    time.sleep(2)

# ---------------- Scenario A: Contact tab ----------------
print("== Contact tab ==", flush=True)
clear_launch()
root, _ = dump("ui-v1.1.1-menu-top.xml")
tap_id(root, "nav_contact")
time.sleep(2)
root, _ = dump("ui-v1.1.1-contact.xml")
shot("05-contact.png")

# ---------------- Scenario B: Order — unscrolled extras state (QA-V11-2) ----------------
print("== Order unscrolled extras ==", flush=True)
clear_launch()
root, _ = dump("ui-v1.1.1-menu-top.xml")
tap_id(root, "nav_order")
time.sleep(2)
root, _ = dump("ui-v1.1.1-order.xml")
tap_id(root, "chip_dish_egg")
time.sleep(1.5)
root, _ = dump("ui-v1.1.1-order-egg.xml")
tap_id(root, "chip_extra_odeng")
time.sleep(1.5)
root, _ = dump("ui-v1.1.1-order-odeng.xml")
tap_id(root, "chip_extra_tteok")
time.sleep(1.5)
root, _ = dump("ui-v1.1.1-order-tteok.xml")
tap_id(root, "btn_qty_plus")
time.sleep(2)
# NO scroll — capture
root, _ = dump("ui-v1.1.1-order-extras.xml")
shot("03-order-extras-qty-unscrolled.png")

# Scroll to reveal actions grid
swipe_up()
root, _ = dump("ui-v1.1.1-order-actions.xml")
shot("04-order-actions.png")

# ---------------- Scenario C: Menu top + fried rice ----------------
print("== Menu screenshots ==", flush=True)
clear_launch()
root, _ = dump("ui-v1.1.1-menu-top.xml")
shot("01-menu-top.png")
# scroll down to Fried Rice tile area
swipe_up()
swipe_up()
root, _ = dump("ui-v1.1.1-menu-fried-rice.xml")
shot("06-menu-fried-rice.png")

# ---------------- Scenario D: back from Order -> Menu ----------------
print("== back from Order -> Menu ==", flush=True)
clear_launch()
root, _ = dump("ui-v1.1.1-menu-top.xml")
tap_id(root, "nav_order")
time.sleep(2)
root, _ = dump("ui-v1.1.1-order-back.xml")
adb("shell", "input", "keyevent", "4")
time.sleep(2)
root, _ = dump("ui-v1.1.1-back.xml")
nm = find_id(root, "nav_menu")
print("  nav_menu selected after back:", nm is not None and nm.get("selected") == "true", flush=True)

print("DONE", flush=True)
