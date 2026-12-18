# Test Plan — Bojji's Kimchi (Native Android App)

- **App under test:** Bojji's Kimchi
- **Package / appId:** `com.bojjis.kimchi.app`
- **Platform:** Android (native, single activity + Material `BottomNavigationView`)
- **Target device:** `R5CX52F15BX`
- **Automation:** Maestro 2.12.1 (`qa/.maestro/flows/`)
- **Reference for content parity:** https://teryoooow.github.io/bojjis-kimchi/ (`index.html` + `styles.css`)

---

## 1. Scope

### In scope

1. **App shell / navigation** — single activity with `bottom_nav` (`nav_menu` / `nav_order` / `nav_contact`), default tab **Menu**, tab switching.
2. **Menu tab** — content parity with the website `index.html`: brand header, "OUR MENU" section, Kimchi card (₱200, half-tub ₱100, BEST SELLER), Fried Rice Kimchi card (₱100 each, 4 toppings), additional-toppings callout (₱25).
3. **Order tab ("Quick Order")** — dish single-select chips, extra topping toggle chips, quantity stepper, summary line and total math/formatting, Copy order / Send via Messenger / Text SMS / Share order actions.
4. **Order math & formatting** — dish subtotal, extras subtotal, grand total, and `en-PH` thousands separators (e.g. `₱1,200`).
5. **Persistence** — order selection survives app restart via `SharedPreferences`.
6. **Contact tab** — Facebook / Messenger / SMS channels and footer (dynamic year).

### Out of scope

- Backend / server integration, ordering fulfillment, inventory.
- Payments / checkout processing.
- Delivery tracking or courier integration.
- Performance / load / stress testing.
- Localisation beyond the single English+Korean menu content.

---

## 2. Environment

| Item | Value |
| --- | --- |
| Device serial (UDID) | `R5CX52F15BX` |
| appId | `com.bojjis.kimchi.app` |
| App label | Bojji's Kimchi |
| Maestro | 2.12.1 |
| Flows | `qa/.maestro/flows/` |
| Syntax check | `bash qa/validate-syntax.sh` |

---

## 3. Expected values (contract)

### 3.1 Prices

| Item | Price |
| --- | --- |
| Kimchi (김치) | ₱200 |
| Half-tub (Kimchi) | ₱100 |
| Fried Rice Kimchi — each dish | ₱100 |
| Additional topping (each) | ₱25 |

Fried rice dish variants (all ₱100): **Egg**, **Odeng**, **Tteokbokki**, **Korean Sausage**.

### 3.2 Summary formulas

- `dishSubtotal = dishPrice × qty`
- `extrasSubtotal = 25 × extrasCount × qty`
- `total = dishSubtotal + extrasSubtotal`

### 3.3 Rendered strings

| Element (id) | Format |
| --- | --- |
| `txt_summary_lines` | `{qty}× {dishName} — ₱{dishSubtotal}` |
| `txt_summary_lines` (with extras) | dish line + `\n+ {extras joined ", "} — ₱{extrasSubtotal}` |
| `txt_summary_total` | `Total: ₱{total}` (thousands separators via `en-PH`) |

Dish names used in summaries: `Kimchi`, `Fried Rice — Egg`, `Fried Rice — Odeng`, `Fried Rice — Tteokbokki`, `Fried Rice — Korean Sausage`.

### 3.4 Sample totals

| Setup | dish line | extras line | total |
| --- | --- | --- | --- |
| Kimchi × 1 | `1× Kimchi — ₱200` | — | `Total: ₱200` |
| Kimchi × 2 | `2× Kimchi — ₱400` | — | `Total: ₱400` |
| Kimchi × 3 | `3× Kimchi — ₱600` | — | `Total: ₱600` |
| Kimchi × 6 | `6× Kimchi — ₱1,200` | — | `Total: ₱1,200` |
| Fried Rice — Egg × 1 + Odeng + Tteokbokki | `1× Fried Rice — Egg — ₱100` | `+ Odeng, Tteokbokki — ₱50` | `Total: ₱150` |
| Fried Rice — Egg × 2 + Odeng + Tteokbokki | `2× Fried Rice — Egg — ₱200` | `+ Odeng, Tteokbokki — ₱100` | `Total: ₱300` |
| Fried Rice — Odeng × 2 + Egg | `2× Fried Rice — Odeng — ₱200` | `+ Egg — ₱50` | `Total: ₱250` |

---

## 4. Flows traceability

| Flow | Covers | Key assertions |
| --- | --- | --- |
| `01-launch-menu.yaml` | Menu tab content parity | Brand header, OUR MENU, Kimchi card (₱200 / half-tub / BEST SELLER), Fried Rice card + toppings, ₱25 callout |
| `02-order-kimchi.yaml` | Order tab default + qty math + copy | `1× Kimchi — ₱200` → `3× … ₱600` → `2× … ₱400`, copy toast (optional) |
| `03-order-fried-rice-extras.yaml` | Dish switch + extras math | Egg dish `₱100`, `+ Odeng, Tteokbokki — ₱50`, `Total: ₱150` → `₱300`, sausage dish name |
| `04-order-grand-total.yaml` | Thousands separator | `6× Kimchi — ₱1,200` / `Total: ₱1,200` |
| `05-persistence.yaml` | SharedPreferences persistence | Odeng + Egg × 2 = `Total: ₱250` survives `stopApp`/`launchApp` |
| `06-contact.yaml` | Contact channels + footer | Contact & Order Channels, Facebook/Messenger/SMS text, footer |

---

## 5. Manual checks (not automatable in Maestro)

Maestro asserts on-screen state only; the following require manual observation on the device:

1. **Messenger intent** — tapping `btn_open_messenger` must open `m.me/bojikimchi` with the order text **URL-encoded** as the `text` parameter (multi-line order pre-filled). Verify no encoding corruption of `×`, `—`, `₱`, emoji.
2. **SMS body** — tapping `btn_open_sms` must open the SMS app to `09614724006` with the order text in the body (via `sms:09614724006?body=…`).
3. **Clipboard content** — after `btn_copy_order`, paste into any text field and confirm the clipboard holds the exact multi-line order text (`Bojji's Kimchi order`, dish line, extras line, `Total:`, `Thank you! 🌶️`).
4. **Share chooser** — tapping `btn_share_order` must present the Android share sheet containing the order text.
5. **Back-button behaviour** — back from a non-default tab returns to Menu (or exits cleanly); back on Menu exits; no crash on repeated back presses.
6. **Footer year** — footer reads `© {current year} Bojji's Kimchi · Handmade with ♥` with the correct year.
7. **External links leave the app** — Facebook (`facebook.com/bojikimchi`) and Messenger (`m.me/bojikimchi`) open the browser/appropriate app; confirm return to the app afterwards.

---

## 6. Entry / Exit criteria

### Entry

- Debug build installed on `R5CX52F15BX` with appId `com.bojjis.kimchi.app`.
- Device connected and authorised (`adb devices`).
- Maestro 2.12.1 on PATH.
- All flows pass `maestro check-syntax` (`bash qa/validate-syntax.sh` → 0 failed).

### Exit

- All 6 Maestro flows pass on the target device.
- All manual checks in §5 pass.
- No open Critical or High severity defects; Medium/Low tracked with owner.

---

## 7. Risks

| Risk | Mitigation |
| --- | --- |
| Copy-toast flakiness (timing/rendering) | Toast assertion marked `optional: true`; clipboard verified manually |
| Regex text matching is full-match | Exact strings authored from contract; special chars (`(`, `.`, `+`) escaped; `.*` / `[\s\S]*` used for partial/multiline |
| Resource-id may include package prefix (`com.bojjis.kimchi.app:id/…`) | All id selectors use `.*` prefix (regex) |
| `scrollUntilVisible` may need tuning on small screens | Direction DOWN used; adjust per-device if elements overshoot |
| Persistence depends on app implementation | Flow 05 uses `stopApp` + `launchApp` **without** `clearState` (does not wipe data) |
| Emoji/Unicode (₱, ×, —, ·, ♥) rendering differences | Assertions use the exact Unicode characters from the contract |
