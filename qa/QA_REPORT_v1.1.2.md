# QA Report — Bojji's Kimchi v1.1.2 (UI-glitch fixes + regression)

**Verdict: PASSED**

- **App under test:** Bojji's Kimchi (`com.bojjis.kimchi.app`)
- **QA date:** 2026-12-18
- **QA type:** On-device, independent (quality agent)
- **Version:** 1.1.2 (versionCode 4, minSdk 24, targetSdk 34) — re-installed with `adb -s R5CX52F15BX install -r` → `Success`, re-confirmed via `dumpsys package`.

---

## 1. Environment / Device

| Item | Value |
| --- | --- |
| Device serial | `R5CX52F15BX` (SM-A556E, Android 17, 1080×2340 @450dpi) |
| Installed version | versionName `1.1.2`, versionCode `4` (confirmed via `dumpsys package`) |
| Maestro | 2.12.1 |
| Density | 450 dpi → 1dp = 2.8125px; 48dp = 135px |

---

## 2. Maestro flow results

Syntax: `bash qa/validate-syntax.sh` → **6 checked, 0 failed**.

Full run: `maestro --udid R5CX52F15BX test qa/.maestro/flows --format junit --output qa/results/junit-v1.1.2.xml` (console log: `qa/results/run-v1.1.2.log`) → **6/6 passed** (2m 33s). `junit-v1.1.2.xml`: `tests=6 failures=0`.

| Flow | Result | Duration |
| --- | --- | --- |
| 01-launch-menu | ✅ PASS | 17s |
| 02-order-kimchi | ✅ PASS | 29s |
| 03-order-fried-rice-extras | ✅ PASS | 32s |
| 04-order-grand-total | ✅ PASS | 34s |
| 05-persistence | ✅ PASS | 29s |
| 06-contact | ✅ PASS | 12s |

No flow-side edits were needed.

---

## 3. Fix verification

Tolerance = Euclidean channel distance (noted per check). All measurements deterministic (PIL pixel sampling + uiautomator hierarchy), no vision-model credits used.

### 3.1 GLITCH 1 — Active bottom-nav icon was invisible (amber icon on amber indicator)

Fix: `color/nav_icon_tint.xml` → checked icon `@color/menu_red_bar` `#65100D`, default cream `#FBF4E8`; label tint unchanged (`nav_item_tint.xml`: amber checked / cream default). Verified icon visibility on all three active tabs.

| Tab (active) | Amber pill bbox | Dark icon glyph px (≥100 req) | Glyph bbox / centre | Inset from pill (L/R/T/B) |
| --- | --- | --- | --- | --- |
| Menu | `[90,2014][269,2103]` (180×90px) | **1272** | `[155,2031][204,2086]` c=(180,2058)=pill centre | 65/65/17/17 |
| Order | `[450,2014][629,2103]` | **1880** | `[515,2031][564,2086]` c=(540,2058) | 65/65/17/17 |
| Contact | `[810,2014][989,2103]` | **755** | `[875,2034][924,2083]` c=(900,2058) | 65/65/20/20 |

- **Active icon visible & centred**: dark `#65100D` glyph pixels far exceed 100 on every tab; glyph centre exactly equals pill centre; positive insets on all sides → icon fully inside pill, no clipped glyph.
- **Inactive icons cream** `#FBF4E8` (0 dark): menu-active shot → order 1880 / contact 736 cream px; order-active → menu 1231 / contact 736; contact-active → menu 1231 / order 1880.
- **Active label amber accent**: Menu 874 / Order 854 / Contact 1136 amber px (0 cream); inactive labels cream 697–934 px (0 amber).
- **Hierarchy** `selected=true` on the active nav item in each of the three dumps (Menu/Order/Contact), others `false`.

**Result: PASS** — icon now clearly visible (dark-on-amber) on all three tabs.

Screenshots: `qa/screenshots-v1.1.2/nav-menu-active.png`, `nav-order-active.png`, `nav-contact-active.png`.

### 3.2 GLITCH 2 — Fried Rice title wrapped mid-Hangul + ₱100 pill overlapped title

Fix: `layout/section_menu.xml` `card_rice` — `txt_rice_title` now `AppCompatTextView`, `maxLines=1`, `autoSize 12–19sp` (text unchanged `Fried Rice Kimchi (김치볶음밥)`); `txt_rice_price` moved to the card wrapper (`top|end`, `translationY=-12dp`), `clipChildren=false`.

| Finding | Expected | Measured evidence | Result |
| --- | --- | --- | --- |
| Title text | exact full string | `txt_rice_title` text = `Fried Rice Kimchi (김치볶음밥)` | ✅ PASS |
| Single line | height ~60–90px | bounds `[106,701][974,774]` h=**73px** (26dp); glyph rows = **one** band `[716,766]` | ✅ PASS |
| Hangul unbroken | no mid-word break | glyph x-extent `[191,888]` w=698 of 868 (slack 170px); **0** intra-line gaps >40px | ✅ PASS |
| Title vs price a11y | no intersect | title `[106,701][974,774]` vs price `[722,628][979,681]` → y-intersection **0** | ✅ PASS |
| Pill + text present | red pill + cream text | red `#B3231A` n=**8499**, white `₱100 each` n=**1863** | ✅ PASS |
| Pill clearance | pill bottom above title glyphs | pill bottom **681** → first glyph row **716** = **35px (12.4dp)** | ✅ PASS |

Screenshot: `qa/screenshots-v1.1.2/02-menu-fried-rice.png`; hierarchy `qa/results/ui-v1.1.2-menu-fried-rice.xml`.

**Result: PASS** — title is a single unbroken line and the ₱100 pill floats clear above it.

### 3.3 GLITCH 3 — Header off-centre

Fix: `gravity="center_horizontal"` on the cream sheet + `layout_gravity="center_horizontal"` on `txt_brand` and the OUR MENU row (emblem already `top|center_horizontal`).

| Element | Hierarchy bounds | Centre x | Target | Result |
| --- | --- | --- | --- | --- |
| `txt_brand` | `[275,483][804,595]` | **539.5** | 540 | ✅ PASS |
| OUR MENU row | `[177,618][902,720]` (chili+heading+hangul) | **539.5** | 540 | ✅ PASS |
| Emblem `img_logo` | `[415,185][663,370]` | **539.0** | 540 | ✅ PASS |
| Tagline left | `txt_tagline_top` `[67,247][399,326]` | present | — | ✅ PASS |
| Tagline right | `txt_tagline_bottom` `[680,247][1013,326]` | present | — | ✅ PASS |

PIL cross-check: `txt_brand` glyph centre 539.5; heading glyph centre 536.0 (within ±15); tagline `ink_soft` pixels left=8255 / right=8967.

Screenshot: `qa/screenshots-v1.1.2/01-menu-top.png`; hierarchy `qa/results/ui-v1.1.2-menu-top.xml`.

**Result: PASS** — header, OUR MENU row and emblem all centred at ~540.

---

## 4. Regression checks (evidence-based)

| Check | Result | Evidence |
| --- | --- | --- |
| Contact rows body `#65100D` | ✅ PASS | dominant: facebook **90.5%**, messenger **90.7%**, sms **92.6%**; cream title + wheat subtitle + 2dp amber top rule (5052px each) |
| Order extras unscrolled total visible | ✅ PASS | `txt_summary_total` `Total: ₱300` `[145,1774][935,1850]` h=**76px** (≥50px), bottom 1850 inside `section_order` viewport `[0,89][1080,1980]`; dark glyph 7.4%, ticket cream 90.6% |
| Action-button 2×2 grid (scrolled) | ✅ PASS | all 4 buttons 412×146px = **146×52dp** (≥48dp) |
| Touch targets ≥48dp | ✅ PASS | nav 128×80dp; dish chips 114–206×48dp; extra chips 54–126×48dp; qty 48×48dp; links 332×68dp (fully-visible states) |
| Overlap / clipping scan | ✅ PASS | menu-top / menu-fried-rice / order / contact / order-extras: no unexpected overlaps; only intentional Kimchi `₱200` pill-over-title-band (unchanged design); no text exceeds parent bounds |
| Back from Order → Menu | ✅ PASS | `keyevent 4` → `nav_menu selected=true` |
| Copy order toast | ✅ PASS | logcat `VRI[Toast] reportDrawFinished` + `performShowLocked Toast` + `Toast already killed. pkg=com.bojjis.kimchi.app` |

Screenshots: `qa/screenshots-v1.1.2/05-contact.png`, `04-order-extras-unscrolled.png`.

---

## 5. Findings

**No new issues found.** All three v1.1.2 glitch fixes verified. No CRITICAL, HIGH, MEDIUM, LOW, or new INFORMATIONAL findings.

---

## 6. Residual notes (expected, not defects)

- The Kimchi `₱200` pill still overlaps the Kimchi title-band's empty right padding — intentional original design (unchanged); the actual centred glyphs clear it.
- The action-button row sits **below the fold** in the unscrolled extras state (`btn_copy_order` 68px / 24dp visible; `btn_open_*` off-screen). Expected — user scrolls to reach actions; §4 confirms full 52dp grid once scrolled.
- `overlap_check.py` flags nav labels "behind nav(1980)" — false positive: the bottom-nav bar legitimately spans 1980–2205 and its labels sit inside it.
- uiautomator reports clipped bounds for the partially-scrolled action buttons (44dp / 24dp) in unscrolled dumps — scroll artefacts, not real target-size violations.

---

## 7. Screenshots (`qa/screenshots-v1.1.2/`)

| File | Content |
| --- | --- |
| nav-menu-active.png | Nav bar, Menu active — dark icon on amber pill |
| nav-order-active.png | Nav bar, Order active |
| nav-contact-active.png | Nav bar, Contact active |
| 01-menu-top.png | Menu top: centred header, OUR MENU row |
| 02-menu-fried-rice.png | Fried Rice card: single-line title + floating ₱100 each pill |
| 04-order-extras-unscrolled.png | Order extras qty 2, unscrolled — total fully visible |
| 05-contact.png | Contact tab — dark-crimson channel rows |

Hierarchy dumps: `qa/results/ui-v1.1.2-*.xml`. Analysis scripts: `qa/analysis-v112/`.

---

## 8. Limitations

- No vision-model credits — screenshots verified **deterministically** via PIL pixel sampling + uiautomator hierarchy bounds (no human/LLM visual inspection).
- On-device clipboard read-back unavailable on Android 17/Samsung (`dumpsys clipboard` empty); copy behaviour verified via toast + passing flow 02.
- Messenger/SMS were not sent (per policy); only handler/chooser opening covered by prior runs (logic unchanged).
- The checked nav icon (`#65100D`) is the same colour as the nav bar body, so pixel colour alone cannot distinguish "icon overflowing the pill" from the body; overflow was ruled out by geometry (glyph centred with 65px L/R and 17–20px T/B insets, icon is a fixed 24dp vector inside a 64×32dp pill).
- Only the debug build was exercised.

---

## 9. Conclusion

Version 1.1.2 (versionCode 4) confirmed installed. All 6 Maestro flows pass (6/6, `tests=6 failures=0`). All three user-reported glitches are fixed and verified on-device with measured evidence: the active nav icon is now dark `#65100D` and clearly visible on the amber pill (755–1880 glyph px per tab, centred, fully inside the pill); the Fried Rice title renders as a single auto-sized line with unbroken Hangul and the `₱100 each` pill floating 35px clear above it; and the header/OUR MENU row/emblem are all centred at x≈539–540. Regression spot-checks (contact rows, unscrolled total visibility, touch targets, back-nav, copy toast) all pass. **Verdict: Passed.**
