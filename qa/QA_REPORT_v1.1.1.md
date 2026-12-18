# QA Report — Bojji's Kimchi v1.1.1 (fix verification + regression)

**Verdict: PASSED**

- **App under test:** Bojji's Kimchi (`com.bojjis.kimchi.app`)
- **QA date:** 2026-12-18
- **QA type:** On-device, independent (quality agent)
- **Version:** 1.1.1 (versionCode 3, minSdk 24, targetSdk 34)
- **APK:** `app/build/outputs/apk/debug/app-debug.apk` (7,878,492 bytes) — re-installed with `adb -s R5CX52F15BX install -r` → `Success`, version re-confirmed via `dumpsys package`.

---

## 1. Environment / Device

| Item | Value |
| --- | --- |
| Device serial | `R5CX52F15BX` (SM-A556E, Android 17, 1080×2340 @450dpi) |
| Installed version | versionName `1.1.1`, versionCode `3` (confirmed via `dumpsys package`, before and after reinstall) |
| Maestro | 2.12.1 |
| Density | 450 dpi → 1dp = 2.8125px; 48dp = 135px; 2dp = 5.6px |

---

## 2. Maestro flow results

Syntax: `bash qa/validate-syntax.sh` → **6 checked, 0 failed**.

Full run: `maestro --udid R5CX52F15BX test qa/.maestro/flows --format junit --output qa/results/junit-v1.1.1.xml` (console log: `qa/results/run-v1.1.1.log`) → **6/6 passed** (2m 28s). `junit-v1.1.1.xml`: `tests=6 failures=0`.

| Flow | Result | Duration | Notes |
| --- | --- | --- | --- |
| 01-launch-menu | ✅ PASS | 17s | Menu parity; scroll fix from v1.1 retained. |
| 02-order-kimchi | ✅ PASS | 29s | Qty math, copy toast. |
| 03-order-fried-rice-extras | ✅ PASS | 31s | Egg + Odeng/Tteokbokki math. |
| 04-order-grand-total | ✅ PASS | 31s | Thousands separator. |
| 05-persistence | ✅ PASS | 28s | Total survives stop/relaunch. |
| 06-contact | ✅ PASS | 11s | Channels + footer. |

No flow-side edits were needed in this run.

---

## 3. Fix verification

Tolerance = Euclidean RGB distance ≤ 28 (JPEG/AA). "dom" = dominant colour in the sampled region; "%" = pixel share matching the expected token.

### 3.1 QA-V11-1 — Contact channel rows (expected `#65100D` body, thin amber top rule, cream text)

| Finding | Expected | Measured evidence | Result |
| --- | --- | --- | --- |
| Row body colour | dark crimson `#65100D` | dom `#65100D`: link_facebook **92.5%**, link_messenger **92.3%**, link_sms **93.5%** (body region, tol 28) | ✅ PASS |
| Amber top rule | amber `#E3A24A`, thin (≤3dp) | dom `#E3A24A` **99.8%**; rule thickness **6px = 2.1dp** (amber runs at x=540: y403–409 / 629–635 / 855–861) | ✅ PASS |
| Title text | cream `#FFF7EC` | glyph share: Facebook **17.9%**, Messenger **21.0%**, SMS **10.3%** (on crimson body) | ✅ PASS |
| Subtitle text | wheat `#F5DAAB` | `facebook.com/bojikimchi` **12.0%** | ✅ PASS |

Screenshot: `qa/screenshots-v1.1.1/05-contact.png`. Row bounds (hierarchy): link_facebook `[73,403][1007,595]`, link_messenger `[73,629][1007,821]`, link_sms `[73,855][1007,1047]` — each 192px (68dp) tall.

### 3.2 QA-V11-2 — Order summary total visible without scrolling

| Finding | Expected | Measured evidence | Result |
| --- | --- | --- | --- |
| Total text-box height | full-height (≥50px / ≥18dp) | `txt_summary_total` `[145,1774][935,1850]` = **76px (27dp)** tall | ✅ PASS |
| Inside scroll viewport | fully above scroll bottom | bottom **1850** vs `section_order` viewport `[0,89][1080,1980]` → **fully inside** (summary_box `[117,1619][963,1878]` fully visible) | ✅ PASS |
| Glyphs rendered | dark `#5E0D0A`-family pixels present | **7.4%** dark-glyph share inside total bounds | ✅ PASS |
| Ticket fill | cream `#F7E8C7` | **90.6%** share inside total bounds | ✅ PASS |

Screenshot (unscrolled, no scroll): `qa/screenshots-v1.1.1/03-order-extras-qty-unscrolled.png`.

### 3.3 2×2 action-button grid (after scroll)

| Button | Bounds | Size | ≥48dp | Text intact |
| --- | --- | --- | --- | --- |
| btn_copy_order | `[117,1512][529,1658]` | 412×146px = **146×52dp** | ✅ | "Copy order" |
| btn_share_order | `[551,1512][963,1658]` | 412×146px = **146×52dp** | ✅ | "Share order" |
| btn_open_messenger | `[117,1681][529,1827]` | 412×146px = **146×52dp** | ✅ | "Send via Messenger" |
| btn_open_sms | `[551,1681][963,1827]` | 412×146px = **146×52dp** | ✅ | "Text SMS" |

Two rows (y1512–1658, y1681–1827) = **2×2 grid**; single-line labels (source `maxLines="1"`, no ellipsis/wrap in hierarchy). Screenshot: `qa/screenshots-v1.1.1/04-order-actions.png`.

---

## 4. Regression checks (evidence-based)

| Check | Result | Evidence |
| --- | --- | --- |
| Bottom-nav active indicator | ✅ PASS | dom `#E3A24A` **88.8%** on all 3 tabs (Menu `[90,2014][270,2104]`, Order `[450,2014][630,2104]`, Contact `[810,2014][990,2104]`) |
| Active nav label | ✅ PASS | amber glyph share: Menu 20.8%, Order 20.1%, Contact 18.6% (0% cream) |
| Inactive nav icon | ✅ PASS | cream `#FBF4E8` glyph share 15.7–40.7% |
| Inactive nav label | ✅ PASS | cream glyph share 15.4–16.9% (0% amber) |
| Nav selected state per tab | ✅ PASS | hierarchy `selected=true` on nav_menu/Order/Contact respectively |
| Touch targets ≥48dp | ✅ PASS | nav 128×80dp; dish chips 114–206×48dp; extra chips 54–126×48dp; qty buttons 48×48dp; action buttons 146×52dp; channel links 332×68dp (fully-visible states) |
| Overlap / clipping scan (Menu/Order/Contact) | ✅ PASS | No unexpected overlaps; only intentional price-pill-over-title-band pairs (Kimchi `₱200`, Fried Rice `₱100 each`) — per spec §5/§6. No text exceeds parent bounds. |
| Back from Order → Menu | ✅ PASS | `input keyevent 4` → `nav_menu selected=true` |
| Copy order toast | ✅ PASS | logcat `Toast show: caller = com.bojjis.kimchi.app.MainActivity.copyOrder:184` |

Menu screenshots: `qa/screenshots-v1.1.1/01-menu-top.png`, `qa/screenshots-v1.1.1/06-menu-fried-rice.png`.

---

## 5. Findings

**No new issues found.** Both prior MEDIUM findings are resolved:

| ID | Severity | Status |
| --- | --- | --- |
| QA-V11-1 (Contact rows amber) | MEDIUM | ✅ FIXED — rows now `#65100D` with 2dp amber top rule |
| QA-V11-2 (Order total clipped) | MEDIUM | ✅ FIXED — total renders at 76px inside viewport |

No CRITICAL, HIGH, MEDIUM, LOW, or new INFORMATIONAL findings.

---

## 6. Residual notes (expected, not defects)

- The 2dp amber top rule on each channel row is the intended fix detail (`bg_channel_row.xml`: `#65100D` body + 2dp amber rule inset 16dp).
- The action-button row sits **below the fold** in the unscrolled extras state (btn_copy_order only 68px visible at `[117,1912][529,1980]`; btn_open_messenger/btn_open_sms off-screen). Expected — the user scrolls to reach the actions; §3.3 confirms the full 52dp grid once scrolled.
- `Send via Messenger` is the tightest label (13sp in a 146dp-wide button) but renders on a single line with no wrap/ellipsis.
- uiautomator reports clipped bounds for partially-scrolled views (e.g. dish chips at 28dp in the scrolled dump, buttons at 24dp in the unscrolled dump). These are scroll artefacts, not real target-size violations.
- `qa/overlap_check.py` flags nav labels as "behind nav(1980)" — false positive: the bottom-nav bar legitimately spans 1980–2205 and its labels sit inside it.

---

## 7. Screenshots (`qa/screenshots-v1.1.1/`)

| File | Content |
| --- | --- |
| 01-menu-top.png | Menu top: header, OUR MENU, Kimchi card |
| 03-order-extras-qty-unscrolled.png | Order extras + qty 2, unscrolled — total visible |
| 04-order-actions.png | 2×2 action-button grid after scroll |
| 05-contact.png | Contact tab — dark-crimson channel rows |
| 06-menu-fried-rice.png | Menu scrolled to Fried Rice tile area |

Hierarchy dumps: `qa/results/ui-v1.1.1-*.xml`.

---

## 8. Limitations

- No vision-model credits available — screenshots were verified **deterministically** via PIL pixel sampling + uiautomator hierarchy bounds (no human/LLM visual inspection).
- On-device clipboard read-back unavailable on Android 17/Samsung (`dumpsys clipboard` empty); copy behaviour verified via source + toast + passing flow 02.
- Messenger/SMS were not sent (per policy); only handler/chooser opening covered by prior runs (logic unchanged).
- Only the debug build was exercised.

---

## 9. Conclusion

Version 1.1.1 confirmed installed. All 6 Maestro flows pass (6/6, `tests=6 failures=0`). Both v1.1 fixes are verified on-device with measured hierarchy + pixel evidence: Contact channel rows are now dark crimson `#65100D` (92.2–93.5%) with a thin 2dp amber top rule and cream text, and the order summary total renders as a full 76px text box fully inside the viewport with dark glyphs on the cream ticket. Regression checks (nav active amber / inactive cream, touch targets, overlap scan, back-nav, copy toast) all pass. **Verdict: Passed.**
