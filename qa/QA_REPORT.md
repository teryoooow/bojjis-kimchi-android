# QA Report — Bojji's Kimchi (Native Android App)

**Verdict: PASSED**

- **App under test:** Bojji's Kimchi (`com.bojjis.kimchi.app`)
- **QA date:** 2026-12-18
- **QA type:** On-device, independent (quality agent)

---

## 1. Environment / Device

| Item | Value |
| --- | --- |
| Device serial (UDID) | `R5CX52F15BX` |
| Device model | SM-A556E (Samsung Galaxy A55) |
| Android version | 17 (API 35) |
| Installed app version | versionName `1.0`, versionCode `1`, minSdk 24, targetSdk 34 |
| App label | Bojji's Kimchi |
| Launch activity | `.MainActivity` |
| Maestro | 2.12.1 |
| APK | `app/build/outputs/apk/debug/app-debug.apk` (7,861,698 bytes) |

Install was verified via `pm list packages` (present) and `dumpsys package`
(`versionCode=1 minSdk=24 targetSdk=34`, `versionName=1.0`).

---

## 2. Maestro flow results

Syntax check: `bash qa/validate-syntax.sh` → **6 checked, 0 failed**.

Full suite run: `maestro --udid R5CX52F15BX test qa/.maestro/flows --format junit --output qa/results/junit.xml`
→ **6/6 passed** (total 2m 31s). `qa/results/junit.xml`: `tests=6 failures=0`.

| Flow | Result | Duration | Notes |
| --- | --- | --- | --- |
| 01-launch-menu | ✅ PASS | 16.3s | Menu content parity (brand, OUR MENU, Kimchi ₱200/half-tub, fried-rice card + toppings, ₱25 callout) |
| 02-order-kimchi | ✅ PASS | 32.5s | Qty math 1→3→2, copy toast visible. *Required a flow fix (scroll) — see §5.* |
| 03-order-fried-rice-extras | ✅ PASS | 30.2s | Egg dish, Odeng+Tteokbokki extras math (₱50→₱100), sausage dish name |
| 04-order-grand-total | ✅ PASS | 32.4s | Thousands separator `6× Kimchi — ₱1,200` / `Total: ₱1,200` |
| 05-persistence | ✅ PASS | 29.1s | Odeng+Egg ×2 = `Total: ₱250` survives stop/relaunch (SharedPreferences) |
| 06-contact | ✅ PASS | 10.0s | Contact channels + footer |

---

## 3. Manual / extra checks

| Check | Result | Evidence |
| --- | --- | --- |
| Menu tab — top content parity | ✅ PASS | `Bojji's Kimchi`, `OUR MENU`, `AUTHENTIC KOREAN KIMCHI`, `Kimchi (김치)`, `₱200`, `Half-tub available for ₱100`, `BEST SELLER`, `메뉴` (hierarchy dump `ui-menu.xml`) |
| Menu tab — fried-rice card | ✅ PASS | `Fried Rice Kimchi (김치볶음밥)`, `₱100 each`, toppings `Egg / Odeng (Fishcake) / Tteokbokki (Ricecake) / Korean Sausage`, `ADD ₱25 FOR ADDITIONAL TOPPINGS!` (`ui-menu-scrolled.xml`) |
| Order tab — default state | ✅ PASS | `Quick Order`, Kimchi chip selected, `1× Kimchi — ₱200`, `Total: ₱200`, qty 1 (`ui-order.xml`) |
| Order tab — after changes | ✅ PASS | Egg dish + Odeng/Tteokbokki + qty 2 → `2× Fried Rice — Egg — ₱200` / `+ Odeng, Tteokbokki — ₱100` / `Total: ₱300` (`ui-order-changed.xml`) |
| Order actions visibility | ✅ PASS | `Copy order`, `Send via Messenger`, `Text SMS`, `Share order` present (`ui-order-actions.xml`) |
| Contact tab | ✅ PASS | `Contact & Order Channels`, `Facebook`, `facebook.com/bojikimchi`, `Messenger`, `Msg us: m.me/bojikimchi`, `SMS`, `SMS: 09614724006` (`ui-contact.xml`) |
| Footer year (dynamic) | ✅ PASS | `© 2026 Bojji's Kimchi · Handmade with ♥` — year 2026 correct |
| Copy order toast | ✅ PASS | Toast `Copied to clipboard!` shown; logcat `Toast show: caller = com.bojjis.kimchi.app.MainActivity.copyOrder:184`; Maestro flow 02 optional toast assert COMPLETED |
| Back from Order tab | ✅ PASS | `input keyevent 4` → returns to **Menu** tab (nav_menu selected, app still foreground) |
| Back from Menu tab | ✅ PASS | second back → exits to launcher (`mCurrentFocus` = launcher) |
| Send via Messenger | ✅ PASS (handler opens, NOT sent) | Opened `com.facebook.katana` (Facebook/Messenger handles `m.me` link); no message sent; pressed back/home |
| Text SMS | ✅ PASS (chooser opens, NOT sent) | Opened Android `ResolverActivity` "Open with … Messages"; no message sent; pressed back |
| Persistence | ✅ PASS | Covered by flow 05 (survives `stopApp`/`launchApp` without clearState) |
| Layout sanity (bounds) | ✅ PASS | No text node out-of-screen, zero-size, or <2px in any captured hierarchy |

**Clipboard content:** verified indirectly — `MainActivity.copyOrder()` sets the primary clip from
`Order.orderText()` (source-confirmed) and the toast fired; `OrderTest` unit tests assert the exact
multi-line string. Direct clipboard read-back via `adb shell dumpsys clipboard` returns empty on this
Android 17 / Samsung (`semclipboard`) build, so the raw pasted string could not be captured on-device.

**URL encoding:** `openMessenger()` builds `https://m.me/bojikimchi?text=` + `Uri.encode(orderText)`;
`openSms()` builds `sms:09614724006?body=` + `Uri.encode(orderText)` (source-confirmed). No
encoding corruption of `×`, `—`, `₱`, or emoji expected; handler opening observed for both.

---

## 4. Confirmed findings

No **CRITICAL / HIGH / MEDIUM / LOW** application defects found.

| ID | Severity | Finding | Evidence | Recommendation |
| --- | --- | --- | --- | --- |
| QA-1 | INFORMATIONAL | Test-flow defect (not an app defect): flow `02-order-kimchi` tapped `.*btn_copy_order` without scrolling; the button sits below the fold in the order `NestedScrollView`, causing `Element not found`. Fixed by adding `scrollUntilVisible` before the tap. | First run: `[Failed] 02-order-kimchi … Element not found: Id matching regex: .*btn_copy_order`; hierarchy showed the button only appears after scrolling (`ui-order-scrolled.xml`). | N/A — flow fixed and re-verified. Keep the scroll step in the flow. |
| QA-2 | INFORMATIONAL | Verification limitation: on-device clipboard read-back unavailable on Android 17/Samsung (`dumpsys clipboard` empty), so clipboard content was verified via source + toast + unit tests rather than a raw paste. | `dumpsys clipboard` → empty output. | Optional: add an instrumented test that reads `ClipboardManager` directly. |

---

## 5. Flow changes made

- `qa/.maestro/flows/02-order-kimchi.yaml` — added a `scrollUntilVisible` (direction DOWN) for
  `.*btn_copy_order` before the copy tap. Re-validated with `bash qa/validate-syntax.sh` (6/6 OK)
  and re-run (flow passes). No other flows modified. No app source modified.

---

## 6. Screenshots (`qa/screenshots/`)

| File | Content |
| --- | --- |
| 01-menu-top.png | Menu tab, top (brand header, OUR MENU, Kimchi card) |
| 02-menu-fried-rice.png | Menu tab scrolled to Fried Rice Kimchi card + ₱25 callout |
| 03-order-default.png | Order tab default state |
| 04-order-extras-qty.png | Order after Egg dish + Odeng/Tteokbokki + qty 2 |
| 05-order-actions.png | Order actions (Copy / Messenger / SMS / Share) |
| 06-copy-toast.png | Copy order toast captured |
| 07-sms-chooser.png | Android resolver ("Open with … Messages") after Text SMS |
| 08-messenger-chooser.png | Facebook/Messenger app opened after Send via Messenger |
| 09-contact.png | Contact tab |

---

## 7. Limitations

- Visual pixel-level overlap/clipping could not be confirmed with a vision model (no credits for the
  vision tool); instead a programmatic bounds check across all hierarchy dumps found no out-of-screen,
  zero-size, or sub-2px text nodes, and every flow's `assertVisible` passed.
- Direct clipboard read-back blocked (see QA-2).
- Messenger/SMS were only verified to open the handler/chooser; no message was sent (per policy).
- Only the debug build was exercised.

---

## 8. Conclusion

All 6 Maestro flows pass, all manual checks pass, and no application defects were found. The single
flow failure during the first run was a test-flow selector/scroll issue that was corrected and
re-verified. **Verdict: Passed.**
