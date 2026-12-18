# Bojji's Kimchi — Android Customer App

Native Android app for **Bojji's Kimchi** (crimson-and-cream tarpaulin look, ported from the
website at `bojjis-kimchi-src/`). Kotlin + XML views + ViewBinding, single activity, three
bottom-navigation tabs: **Menu**, **Order**, **Contact**.

- Package / applicationId: `com.bojjis.kimchi.app`
- Launcher activity: `com.bojjis.kimchi.app.MainActivity`
- minSdk 24 · targetSdk 34 · compileSdk 34 · versionName `1.1.2` (versionCode 4)

## Design (menu artwork theme)

Since v1.1 the UI follows the printed-menu artwork in `design/reference-menu.jpg`
(authoritative spec: `design/design-spec.md`; asset/mapping notes: `design/IMPLEMENTATION.md`):

- **Outer background** — deep crimson vertical gradient (`#98281D → #9E241C → #66110E`) with
  decorative corner ornaments behind the content: amber Korean cloud/scroll motif (top-right),
  small lattice medallion (top-left), large gold lattice medallion (bottom-right).
- **Cream menu sheet** — Menu, Order and Contact tabs each sit on a rounded cream sheet
  (`#FBF8EC`, 24dp corners, 3dp ink border, soft offset shadow) so the crimson backdrop and
  ornaments show around it.
- **Header** — circular brand emblem (ink ring + cream inner ring) straddling the sheet top;
  left/right taglines in ink with amber rule lines above and below; brand name and the whole
  header block are centred horizontally in the sheet.
- **Menu heading** — "OUR MENU" in `sans-serif-black` deep crimson, flanked by red chili vectors
  (the old 🌶️ emoji glyphs are gone).
- **Kimchi card** — wheat title band → orange photo band (circular photo in an ink/cream ring,
  red notched "BEST SELLER" ribbon, red `₱200` price pill) → wheat description band.
- **Fried Rice card** — amber title band with the title on one auto-sized line and the red
  `₱100 each` pill straddling the band's top-right corner (above the title, never over it), cream body, 2×2 pastel topping tiles (egg / odeng / tteok / sausage) laid out
  horizontally: ringed circular photo on the left, name + `₱100` on the right.
- **Ticket callout** — `ADD ₱25 FOR ADDITIONAL TOPPINGS!` on a `#F7E8C7` ticket with a double
  dark-crimson outline and chamfered corners; `+` marks in deep crimson.
- **Channel footer** — dark crimson `#65100D` bar with a gold top rule. Contact rows use circular
  outline icons (globe / messenger / phone) + cream text; a slim bar variant sits at the bottom
  of the Menu sheet.
- **Bottom navigation** — dark crimson bar, cream icons & labels with dark-crimson icons on the
  amber active indicator (`color/nav_icon_tint.xml` icons, `color/nav_item_tint.xml` labels);
  status and navigation bars are `#65100D`.
- **Order tab** — same cream sheet / ink language: deep-crimson "Quick Order" title + amber rule,
  cream dish chips (crimson when selected), pastel extra chips when checked, pill quantity
  buttons, ticket-style summary box with a deep-crimson `Total: ₱…`, crimson primary actions and
  cream outline secondary actions.

All view IDs, contract texts, order logic and permissions are unchanged.

## Features

### Menu tab (default)
- Brand header: logo (`logo_square`), **Bojji's Kimchi**, taglines "AUTHENTIC KOREAN KIMCHI" /
  "HANDMADE • TRADITIONAL RECIPE".
- **OUR MENU / 메뉴** heading.
- **Kimchi (김치)** card — photo, BEST SELLER badge, `₱200`, "Half-tub available for ₱100",
  description.
- **Fried Rice Kimchi (김치볶음밥)** card — `₱100 each`, description, 2×2 topping grid
  (Egg / Odeng (Fishcake) / Tteokbokki (Ricecake) / Korean Sausage, each `₱100`, pastel tiles).
- Gold callout "ADD ₱25 FOR ADDITIONAL TOPPINGS!".

### Order tab — Quick Order builder
Replicates the website's order-builder JS 1:1 (same dish names, prices, summary strings and
order text):
- Dish chips (single-select, default **Kimchi**): Kimchi · ₱200, Fried Rice · Egg / Odeng /
  Tteokbokki / Sausage · ₱100.
- Extra toppings chips (multi-select, ₱25 each per unit): Egg, Odeng, Tteokbokki, Korean Sausage.
- Quantity stepper `−` / `+`, range 1–99.
- Live summary (`1× Kimchi — ₱200`, optional `+ Odeng, Tteokbokki — ₱100` line) and
  `Total: ₱…` with thousands separators (`₱1,200`).
- Actions: **Copy order** (clipboard + "Copied to clipboard!" toast), **Send via Messenger**
  (`https://m.me/bojikimchi?text=…`), **Text SMS** (`sms:09614724006?body=…`), **Share order**
  (system share sheet).
- Order state (dish, extras, qty) is saved to `SharedPreferences` (`bojjis_order`) on every
  change and restored on launch.

### Contact tab
- Rows opening Facebook (`https://www.facebook.com/bojikimchi/`), Messenger
  (`https://m.me/bojikimchi`) and SMS (`sms:09614724006`).
- Footer `© <current year> Bojji's Kimchi · Handmade with ♥`.

### Navigation / back
- Material `BottomNavigationView` (`bottom_nav`) with items `nav_menu`, `nav_order`, `nav_contact`.
- System back: if not on the Menu tab → switch to Menu; on Menu → default (leave app).

## Project structure

```
bojjis-kimchi-app/
├── settings.gradle.kts          # rootProject.name = "BojjisKimchiApp", include(":app")
├── build.gradle.kts             # AGP 8.7.3, Kotlin 2.1.0
├── gradle.properties            # AndroidX, official code style, -Xmx1024m
├── local.properties             # sdk.dir (machine-specific, not committed)
├── gradlew / gradlew.bat        # Gradle wrapper (8.9)
├── qa/                          # device QA flows (Maestro) — owned by QA
└── app/
    ├── build.gradle.kts
    └── src/
        ├── main/
        │   ├── AndroidManifest.xml
        │   ├── java/com/bojjis/kimchi/app/
        │   │   ├── MainActivity.kt   # tabs, order builder wiring, intents, prefs
        │   │   └── Order.kt          # pure order model + math/formatting (JVM-testable)
        │   └── res/
        │       ├── layout/           # activity_main, section_menu, section_order, section_contact
        │       ├── menu/bottom_nav.xml
        │       ├── drawable/         # cards, pills, chips backgrounds, nav icons, launcher fg
        │       ├── drawable-nodpi/   # kimchi/egg/odeng/tteokbokki/sausage/logo/logo_square jpegs
        │       ├── color/            # chip + bottom-nav state selectors
        │       ├── values/           # colors (brand palette), strings, themes
        │       └── mipmap-*/         # launcher icons (reused from pos-app)
        └── test/java/com/bojjis/kimchi/app/
            └── OrderTest.kt          # JUnit4 tests for order math/formatting
```

### Order logic (`Order.kt`)
`object Order` holds `DISHES` (internal names `Kimchi`, `Fried Rice — Egg`, `Fried Rice — Odeng`,
`Fried Rice — Tteokbokki`, `Fried Rice — Korean Sausage`), `EXTRAS`, `EXTRA_PRICE = 25`, and pure
functions: `php()` (₱ + thousands separator), `dishTotal`, `extraTotal`, `total`, `summaryLines`,
`summaryTotal`, `orderText`. No Android imports — covered by `OrderTest` (10 JUnit tests).

## Build & test

Requirements: JDK 17, Android SDK platform 34 + build-tools 34.0.0.

```bash
cd /c/Users/Trackerteer-L7/bojjis-kimchi-app
export ANDROID_HOME=/c/Users/Trackerteer-L7/AppData/Local/Android/Sdk

# Unit tests + debug APK (no daemon, low-memory friendly — ~1 GB heap)
./gradlew --no-daemon testDebugUnitTest assembleDebug
```

Without the wrapper (uses the pre-installed Gradle 8.9 binary):

```bash
bash /c/Users/Trackerteer-L7/.gradle/wrapper/dists/gradle-8.9-bin/90cnw93cvbtalezasaz0blq0a/gradle-8.9/bin/gradle \
  --no-daemon testDebugUnitTest assembleDebug
```

Outputs:
- APK: `app/build/outputs/apk/debug/app-debug.apk`
- Test report: `app/build/reports/tests/testDebugUnitTest/index.html`
  (results XML in `app/build/test-results/testDebugUnitTest/`)

## Install on a device

```bash
adb install -r app/build/outputs/apk/debug/app-debug.apk
# launch
adb shell am start -n com.bojjis.kimchi.app/.MainActivity
```

## Notes & constraints

- **Android only** — no web/iOS target in this project; the website remains the reference.
- **No `INTERNET` permission** is requested. The app never makes network calls; external links
  (Facebook, Messenger, SMS, share) are opened with implicit `ACTION_VIEW` / `ACTION_SEND`
  intents handed to other apps. If no app can handle an intent, a toast
  "No app found to handle this link" is shown. `<queries>` entries in the manifest only declare
  package visibility for https / sms / text-share intents (Android 11+).
- Order state lives in `SharedPreferences` (`bojjis_order`) — cleared by "Clear data"/reinstall.
- All UI copy is US English + Korean menu names inline in the layout XML (single locale, no
  translations folder). Brand palette and tokens come from `bojjis-kimchi-src/styles.css`.
- Menu/contact assets are copied from the website repo into `res/drawable-nodpi/`; launcher icons
  are reused from `pos-app`.
- Debug build is signed with the default debug keystore; no release signing config is included.
- The QR/PDF menu files and the POS app are not part of this module.

## Quality assurance
- **Unit tests:** `./gradlew testDebugUnitTest` → 10/10 passing (`OrderTest`: pricing math, summary/order text formats, ₱ thousands formatting, catalog values).
- **On-device E2E (Maestro 2.12.1):** 6/6 flows passing on Samsung Galaxy A55 (SM-A556E, Android 17 / API 35, serial R5CX52F15BX) — see `qa/`.
- **Independent QA verdict (v1.1.2):** **PASSED** — 6/6 Maestro flows, no findings. v1.1.2 fixed the three user-reported UI glitches (active-nav icon visible as dark glyphs on the amber pill for Menu/Order/Contact; Fried-Rice title one line with the ₱100-each pill clear of glyphs; centred brand & OUR MENU header) and re-verified the v1.1.1 fixes. Reports: `qa/QA_REPORT_v1.1.2.md` / `.json` (history: v1.0, v1.1, v1.1.1).

### Install the debug APK
```bash
adb install -r app/build/outputs/apk/debug/app-debug.apk
```
Or build locally: `./gradlew assembleDebug` (Android SDK platform 34 + JDK 17 required).

### Run the QA flows
```bash
bash qa/validate-syntax.sh
maestro --udid <device-serial> test qa/.maestro/flows --format junit --output qa/results/junit.xml
```
