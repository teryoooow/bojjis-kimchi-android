# QA Report — Bojji's Kimchi v1.1 (menu-artwork restyle)

**Verdict: PASSED WITH CONCERNS**

- **App under test:** Bojji's Kimchi (`com.bojjis.kimchi.app`)
- **QA date:** 2026-12-18
- **QA type:** On-device, independent (quality agent)
- **Version:** 1.1 (versionCode 2, minSdk 24, targetSdk 34)

---

## 1. Environment / Device

| Item | Value |
| --- | --- |
| Device serial | `R5CX52F15BX` (SM-A556E, Android 17, 1080×2340 @450dpi) |
| Installed version | versionName `1.1`, versionCode `2` (confirmed via `dumpsys package`) |
| APK | `app/build/outputs/apk/debug/app-debug.apk` (8,939,326 bytes) |
| Maestro | 2.12.1 |
| Density | 450 dpi → 48dp = 135px |

---

## 2. Maestro flow results

Syntax: `bash qa/validate-syntax.sh` → **6 checked, 0 failed**.

Full run: `maestro --udid R5CX52F15BX test qa/.maestro/flows --format junit --output qa/results/junit-v1.1.xml`
→ **6/6 passed** (2m 35s). `junit-v1.1.xml`: `tests=6 failures=0`.

| Flow | Result | Duration | Notes |
| --- | --- | --- | --- |
| 01-launch-menu | ✅ PASS | 17s | Menu parity. *Needed a flow scroll fix (see §7).* |
| 02-order-kimchi | ✅ PASS | 31s | Qty math 1→3→2, copy toast (optional). |
| 03-order-fried-rice-extras | ✅ PASS | 33s | Egg + Odeng/Tteokbokki math, sausage name. |
| 04-order-grand-total | ✅ PASS | 34s | Thousands separator `6× Kimchi — ₱1,200`. |
| 05-persistence | ✅ PASS | 29s | `Total: ₱250` survives stop/relaunch. |
| 06-contact | ✅ PASS | 11s | Channels + footer. |

---

## 3. Visual-parity checks (PIL sampling — deterministic)

Tolerance = Euclidean RGB distance ≤ 28 (JPEG/AA). "dom" = dominant colour in sampled region; "%" = pixel share matching the expected token.

| # | Check (expected) | Measured evidence | Result |
| --- | --- | --- | --- |
| 1 | Status bar dark crimson `#65100D` | dom `#65100D` (92.3%) | ✅ PASS |
| 2 | Outer bg gradient `#98281D→#9E241C→#66110E` | top `#98281D` (100%), mid `#9D241C`, bottom `#751612` (dark-crimson family, 97.5%) | ✅ PASS |
| 3 | Cream menu sheet `#FBF8EC` | dom `#FBF8EC` (100% in clean strip; 27.5% global) | ✅ PASS |
| 4 | "OUR MENU" deep crimson `#5E0D0A` | 42.4% deep-crimson text pixels in heading box | ✅ PASS |
| 5 | Red chili flanking heading | 21.1% red + 132 green-stem pixels (chili_green blend `#A1B78D`) | ✅ PASS |
| 6 | Tagline amber rules `#E3A24A` | exact `#E3A24A` at y230–235 & y337–342 (x67–398) | ✅ PASS |
| 7 | Amber/gold corner ornament (top-right) | 35.1% amber/orange blend (tol 45) in top-right | ✅ PASS |
| 8 | Kimchi wheat title band `#F5DAAB` | dom `#F5DAAB` (91–94%) | ✅ PASS |
| 9 | Kimchi orange band `#E17A1D` | dom `#E17A1D` (55–100%) | ✅ PASS |
| 10 | Kimchi BEST SELLER ribbon `#B3231A` | dom `#B3231A` (85–86%) | ✅ PASS |
| 11 | Kimchi price pill `#B3231A` | dom `#B3231A` (70–76%) | ✅ PASS |
| 12 | Kimchi wheat-low desc band `#F5D9AA` | dom `#F5D9AA` (77–83%) | ✅ PASS |
| 13 | Kimchi ringed circular photo | scan: orange→`#241F1D` ink ring→`#FBF4E8` cream ring→photo | ✅ PASS |
| 14 | Fried Rice amber title band `#F7C580` | dom `#F7C580` (66%) | ✅ PASS |
| 15 | Fried Rice price pill `#B3231A` | dom `#B3231A` (63%) | ✅ PASS |
| 16 | Fried Rice card cream body `#FBF6EA` | dom `#FBF6EA` (45.5%) | ✅ PASS |
| 17 | Topping tiles egg `#F4E39B` / odeng `#A8D5C5` / tteok `#F5C2CE` / sausage `#D9CEF0` | 98.8% / 90.8% / 84.0% / 90.3% | ✅ PASS |
| 18 | Ticket callout `#F7E8C7` + deep-crimson outline | fill `#F7E8C7` (71.7%), text/+/chamfer `#5E0D0A` | ✅ PASS |
| 19 | Menu footer strip `#65100D` | y1720–1820 = `#65100D` with `#FFF7EC` text | ✅ PASS |
| 20 | Bottom nav bar `#65100D` | dom `#65100D` (89%) | ✅ PASS |
| 21 | Nav active indicator amber `#E3A24A` | dom `#E3A24A` (88.8%) on all 3 tabs | ✅ PASS |
| 22 | Nav inactive icon cream `#FBF4E8` | glyph `#FBF4E8` | ✅ PASS |
| 23 | Order dish chip selected crimson `#9E241C` + white text | bg `#9E241C` (60%), text `#FBF6EA` off-white | ✅ PASS |
| 24 | Order chip unselected cream | bg `#FBF8EC` (81%) | ✅ PASS |
| 25 | Checked extra chips pastel | Odeng `#A8D5C5` (59%), Tteokbokki `#F5C2CE` (58%) | ✅ PASS |
| 26 | Order summary ticket cream `#F7E8C7` | dom `#F7E8C7` (80.9%) | ✅ PASS |
| 27 | **Contact channel rows dark crimson `#65100D`** | **body = amber `#E3A24A` (see QA-V11-1)** | ❌ FAIL |

---

## 4. Additional UI checks (deterministic, hierarchy-based)

| Check | Result | Evidence |
| --- | --- | --- |
| Touch targets ≥48dp | ✅ PASS | nav 128×80dp; dish chips ≥114×48dp; extra chips ≥54×48dp; qty buttons 48×48dp; action buttons 300×52dp; channel links 332×68dp |
| Text/clipping (bounds vs viewport) | ✅ PASS (1 exception) | No text off-screen or clipped by bars; only exception = summary total (QA-V11-2) |
| Text/text overlap | ✅ PASS | Only intentional pairs: price pill over card title band (Kimchi `₱200` × title; Fried Rice `₱100 each` × title) — per spec §5/§6 |
| Text exceeding parent bounds | ✅ PASS | none |
| Nav selected state per tab | ✅ PASS | hierarchy `selected=true` on nav_menu/Order/Contact respectively |
| Active vs inactive nav colour | ✅ PASS | active icon pill + label `#E3A24A`; inactive icon/label glyph `#FBF4E8` (measured per tab) |
| Dish chip selected vs unselected | ✅ PASS | selected crimson bg + off-white text; unselected cream bg + ink `#241F1D` text |
| Extra chip checked vs unchecked | ✅ PASS | checked pastel fill; unchecked cream |

---

## 5. Manual checks

| Check | Result | Evidence |
| --- | --- | --- |
| Back from Order tab → Menu | ✅ PASS | `input keyevent 4` → `nav_menu selected=true`, "OUR MENU" visible |
| Copy order toast | ✅ PASS | logcat `Toast show: caller = com.bojjis.kimchi.app.MainActivity.copyOrder:184` |
| Footer year | ✅ PASS | `© 2026 Bojji's Kimchi · Handmade with ♥` |
| Summary math with extras | ✅ PASS | `2× Fried Rice — Egg — ₱200` / `+ Odeng, Tteokbokki — ₱100` / `Total: ₱300` |
| Clipboard read-back | ⚠️ LIMITATION | `dumpsys clipboard` empty on Android 17/Samsung (same as v1.0) |

---

## 6. Findings

| ID | Severity | Finding | Evidence | Recommendation |
| --- | --- | --- | --- | --- |
| QA-V11-1 | MEDIUM | **Contact tab channel rows render amber (`#E3A24A`) instead of the specified dark crimson (`#65100D`)** — spec §8 & acceptance §4 require a dark-crimson bar with cream text/circular-outline icons. The rendered rows are amber-bodied with a dark-crimson *filled* icon circle. | Pixel samples: row bodies (500,500)/(500,720)/(500,940) = `#E3A24A`; icon circles (100,500) = `#65100D`. `screenshots-v1.1/07-contact.png`. | Re-tint `bg_channel_row` to `#65100D` and restore cream-outline circular icons, or update the written spec if amber was the intended artwork reading. |
| QA-V11-2 | MEDIUM | **Order summary total is clipped in the unscrolled extras state.** With extras added, the summary grows to 2 lines and `txt_summary_total` is squeezed to 14px (y1966–1980) with **zero** rendered text pixels — "Total: ₱300" is invisible until the user scrolls. Violates spec §3 "no clipped text". | 06 screenshot: `txt_summary_total` bounds [156,1966][924,1980]; pixels y1960–1979 all `#F7E8C7` (no glyphs). After scroll (08 screenshot) total renders at [156,964][924,1043] (79px). Flow 03 still passes because Maestro asserts the accessibility node, not rendered pixels. | Let the summary box grow (wrap-content) or reserve height for the total line; re-verify visually, not just via accessibility. |
| QA-V11-3 | INFORMATIONAL | Test-flow defect (not an app defect): `01-launch-menu` scrolled to the Fried Rice title but the taller restyled card left the description + topping grid below the fold. | First run: `Assertion is false: "Wok-tossed kimchi fried rice — pick your favorite topping!" is visible`. | Fixed by adding `scrollUntilVisible` for the description and the last topping (see §7). |

No CRITICAL or HIGH defects found.

---

## 7. Flow changes made (qa/.maestro/flows only — no app source touched)

- `qa/.maestro/flows/01-launch-menu.yaml` — added two `scrollUntilVisible` steps (description text, then `Korean Sausage`) after the `₱100 each` assertion so the taller restyled Fried Rice card's description + 2×2 topping grid scroll into view before asserting. Re-validated (`6 checked, 0 failed`) and re-run (passes).

---

## 8. Screenshots (`qa/screenshots-v1.1/`)

| File | Content |
| --- | --- |
| 01-menu-top.png | Menu top: header, OUR MENU, full Kimchi card, crimson gradient + ornaments |
| 02-menu-kimchi-card.png | Kimchi card centred (wheat/orange/wheat bands, ribbon, pill, ringed photo) |
| 03-menu-fried-rice.png | Fried Rice card + 2×2 pastel tiles |
| 04-menu-callout.png | Ticket callout + footer strip + bottom nav |
| 05-order-default.png | Order default (Kimchi selected, qty 1) |
| 06-order-extras-qty.png | Egg + Odeng/Tteokbokki + qty 2 (shows clipped total) |
| 07-contact.png | Contact tab (amber channel rows — see QA-V11-1) |
| 08-order-extras-scrolled.png | Order extras scrolled (total visible — contrast to 06) |

---

## 9. Limitations

- The reference artwork (`design/reference-menu.jpg`) could not be visually inspected (no vision-model credits), so parity was verified against the **written** design spec (§1 palette, §2 elements, §4 checklist) only.
- On-device clipboard read-back unavailable on Android 17/Samsung (`dumpsys clipboard` empty); clipboard content verified via source + toast + unit tests (as in v1.0).
- Messenger/SMS were not sent (per policy); only handler/chooser opening was previously verified (unchanged logic in v1.1).
- Only the debug build was exercised.

---

## 10. Conclusion

All 6 Maestro flows pass, all palette checks pass except the Contact channel-row colour, all touch targets ≥48dp, nav/chip state colours correct, no problematic overlaps, and back-nav/copy-toast behave. Two MEDIUM issues remain: (1) Contact channel rows are amber instead of the spec's dark crimson, and (2) the order total is visually clipped in the unscrolled extras state (hidden until scroll). **Verdict: Passed with concerns.**
