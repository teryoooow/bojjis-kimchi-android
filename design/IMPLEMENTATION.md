# Design implementation notes — menu artwork theme (v1.1)

What was built to apply the printed-menu artwork (`design/reference-menu.jpg`) according to
`design/design-spec.md`, and which resource implements which element. No behaviour, ID, text,
permission or dependency changed.

## Colour tokens (`res/values/colors.xml`)

Added from the artwork: `menu_red_bar #65100D`, `heading_red #6B1410`, `heading_red_deep #5E0D0A`,
`ribbon_red #B3231A`, `amber #E3A24A`, `wheat_band #F5DAAB`, `orange_band #E17A1D`,
`wheat_band_low #F5D9AA`, `amber_band #F7C580`, `sheet_cream #FBF8EC`, `card_cream #FBF6EA`,
`ticket_cream #F7E8C7`, `tin_white #FFF7EC`, `outer_bg_top #98281D`, `outer_bg_bottom #66110E`,
`chili_green #4C7A34`. Re-sampled: `egg #F4E39B`, `odeng #A8D5C5` (`tteok`, `sausage`, `ink`,
`ink_soft`, `ink_muted` unchanged).

## Theme (`res/values/themes.xml`, `res/color/`)

| Element | Resource |
|---|---|
| status / navigation bar `#65100D` | `Theme.BojjisKimchi` (`android:statusBarColor`, `android:navigationBarColor`) |
| nav active indicator amber | `Widget.Bojjis.NavIndicator` |
| nav icon/label tint (checked amber, unchecked cream) | `color/nav_item_tint.xml` |
| nav icon tint (checked dark crimson on the amber pill, unchecked cream) | `color/nav_icon_tint.xml` |
| dish chip (cream → crimson/white) | `color/chip_dish_bg.xml`, `color/chip_dish_text.xml` |
| extra chip (cream → wheat) | `color/chip_extra_bg.xml`, `color/chip_extra_text.xml` |
| per-flavour extra chip tint | `color/chip_extra_{egg,odeng,tteok,sausage}_bg.xml` |
| primary / secondary / qty buttons | `Widget.Bojjis.Button.{Primary,Secondary,Qty}` |
| display title style | `Bojjis.SectionTitle`, `Bojjis.OrderLabel` |

## Drawables

### New

| Drawable | Purpose |
|---|---|
| `bg_crimson.xml` (updated) | outer gradient `#98281D → #9E241C → #66110E` |
| `bg_sheet.xml` | cream menu sheet: `#FBF8EC`, 24dp radius, 3dp ink border, 6dp soft offset shadow |
| `ic_ornament_cloud.xml` | amber Korean cloud/scroll motif (top-right, alpha 0.5) |
| `ic_lattice_seal.xml` | Korean lattice medallion (top-left 68dp alpha 0.45, bottom-right 170dp alpha 0.4) |
| `ic_chili.xml` | red chili vector flanking "OUR MENU" (replaces 🌶️ emoji TextViews) |
| `bg_band_wheat_top.xml` | Kimchi card title band `#F5DAAB`, top corners 22dp |
| `bg_band_wheat_bottom.xml` | Kimchi card description band `#F5D9AA`, bottom corners 22dp |
| `bg_band_amber_top.xml` | Fried Rice card title band `#F7C580`, top corners 22dp |
| `bg_ribbon_best.xml` | red notched "BEST SELLER" ribbon (`#B3231A`, dark-crimson outline) |
| `bg_card_border.xml` | 3dp ink border overlay drawn over edge-to-edge card bands |
| `bg_photo_ring.xml` | ink outer ring behind the circular kimchi photo (`img_kimchi`) |
| `bg_photo_ring_white.xml` | white ring + ink outline behind topping photos |
| `bg_logo_emblem.xml` | cream emblem disc with 3dp ink ring behind `img_logo` |
| `bg_callout.xml` (replaced) | ticket vector: `#F7E8C7`, chamfered corners, double dark-crimson outline |
| `bg_footer_bar.xml` | slim dark-crimson `#65100D` strip with gold top rule (Menu sheet) |
| `bg_channel_row.xml` | dark-crimson rounded channel row with gold rule (Contact tab) |
| `bg_circle_outline.xml` | circular outline behind channel icons |
| `bg_price_pill.xml` (updated) | `#B3231A` pill, dark-crimson 2dp stroke, radius 20dp |
| `bg_card.xml` (updated) | `#FBF6EA` card, 3dp ink border, 22dp radius, 4dp hard shadow |
| `bg_summary.xml` (updated) | ticket-style summary box: `#F7E8C7`, double dark-crimson border |
| `bg_topping_*.xml` (updated) | pastel tiles with 1.5dp ink border, radius 14dp |
| `bg_bottom_nav.xml` (updated) | `#65100D` bar with 2dp amber top rule |
| `ic_globe.xml`, `ic_messenger.xml`, `ic_phone.xml` | channel icons, `tin_white` |

### Unchanged / now unused
`bg_badge_best.xml`, `bg_circle_crimson.xml`, `bg_circle_gold.xml` are kept in the tree but are no
longer referenced (the ribbon, channel rows and emblem replace them). Layouts are plain views, so
nothing references them at runtime.

## Layouts

- `activity_main.xml` — `content` FrameLayout gains three non-interactive `ImageView` ornaments
  **before** the `section_*` includes (so they sit behind the sheets). `bottom_nav` unchanged.
- `section_menu.xml` — root column → cream sheet (`bg_sheet`):
  1. header `FrameLayout`: flanking tagline blocks (amber rules above/below, ink text) + centred
     100dp emblem (`img_logo` 88dp circular, ink ring / cream inner ring) shifted up 28dp so it
     straddles the sheet top edge; `txt_brand` below in `heading_red`; the sheet column has
     `gravity="center_horizontal"` (plus explicit `layout_gravity` on `txt_brand` and the
     heading row) so brand + heading centre on the sheet.
  2. heading row: `ic_chili` · `txt_menu_heading` (`sans-serif-black`, `heading_red_deep`) ·
     `txt_menu_hangul` · `ic_chili`.
  3. `card_kimchi`: wheat title band (`txt_kimchi_title`) → orange band (`img_kimchi` 170dp in
     ink ring with cream inner ring, `badge_best_seller` ribbon left, `txt_kimchi_price` pill
     straddling the band edge right) → `txt_kimchi_note` → wheat description band
     (`txt_kimchi_desc`).
  4. `card_rice`: vertical column — amber title band (`FrameLayout` with `bg_band_amber_top`,
     padding 14dp L/R · 26dp top · 10dp bottom) holding the single-line, auto-sized
     `AppCompatTextView` `txt_rice_title` (12–19sp uniform, maxLines 1, centred, no padding so
     its bounds are just the text line); `txt_rice_price` pill is a sibling of the card after
     `bg_card_border` (so it draws over the ink border), `top|end`, 12dp end margin,
     `translationY=-12dp` → straddles the band's top-right corner above the title line; then
     `txt_rice_desc` on cream; 2×2 pastel tiles, each horizontal — 54dp ringed circular photo
     left, name (bold ink) + `₱100` (ink-muted bold) right.
  5. ticket callout (`txt_toppings_callout` + `+` marks in `heading_red_deep`).
  6. slim channel strip (`bg_footer_bar`): globe/messenger/phone icons + `facebook.com/bojikimchi`
     / `m.me/bojikimchi` / `09614724006` — id-less static views, so no ID collisions with the
     Contact tab rows.
- `section_order.xml` — cream sheet, deep-crimson "Quick Order" title + amber rule, `card_order`
  (`bg_card`), dish/extra chips with the selectors above, pill qty buttons, ticket summary box,
  crimson primary / cream outline secondary buttons.
- `section_contact.xml` — cream sheet, deep-crimson title + amber rule, `link_facebook` /
  `link_messenger` / `link_sms` rows restyled as `bg_channel_row` (circular outline icon + cream
  title + wheat sub-text + amber chevron), `txt_footer` unchanged on the crimson backdrop.

## Verification

- `gradle --no-daemon testDebugUnitTest assembleDebug` → BUILD SUCCESSFUL, 10/10 unit tests.
- `aapt2 dump badging` → `package: name='com.bojjis.kimchi.app' versionCode='2' versionName='1.1'`.
- `aapt2 dump xmltree` on the four layouts + `menu/bottom_nav.xml`: every ID in
  `design/design-spec.md` §3 present, every contract string literal present verbatim.

## Compromises / notes

- The header emblem is raised over the sheet's top edge with `translationY` (no negative margins),
  and the tall bottom-right lattice medallion is partly covered by the sheet — it reads as corner
  art around the cream frame, as in the artwork's border strip.
- The callout ticket is a stretched 360×72 vector; the chamfer depth scales slightly with the
  callout's measured height.
- Topping tiles fall back to wrapping long words at ≤360dp screens (`Tteokbokki (Ricecake)` wraps
  at the space); no text is clipped or ellipsized.
- The "large chili accent near the sheet top-right" from the spec is optional and was left out to
  keep the header taglines clear.

## v1.1.1 fixes (QA-V11-1, QA-V11-2)

- **QA-V11-1 — Contact channel rows now dark crimson.** `bg_channel_row.xml` previously stacked a
  second `<item>` that was a full-body amber rectangle (only `top="2dp"` + left/right insets, no
  height), so the amber covered the whole row body. Rebuilt as: (1) dark-crimson `@color/menu_red_bar`
  rounded rect (2dp ink stroke, 16dp corners) and (2) a real 2dp-high amber top rule
  (`android:height="2dp"` + `android:gravity="top"`, 16dp side insets, 1dp corners). No layout
  change was needed in `section_contact.xml` — it has no `backgroundTint`/override on
  `link_facebook`/`link_messenger`/`link_sms`; icon circles (`bg_circle_outline`) and cream
  (`tin_white` / `wheat_band`) text are unchanged.
- **QA-V11-2 — Order summary total visible without scrolling.** Compacted `section_order.xml` so the
  ticket summary including `Total: …` fits inside the unscrolled NestedScrollView in the 2-line
  extras state: 4 action buttons → 2×2 grid (row 1 `btn_copy_order`+`btn_share_order`, row 2
  `btn_open_messenger`+`btn_open_sms`, each `0dp`/weight 1, 146dp wide, 13sp labels, 4dp side
  padding, min height 52dp); heading 26→23sp, subtitle 13→12sp, label margins 2/14/14 top + 8 bottom
  → 0/10/10 + 4, chip vertical spacing 6→4dp, rule marginTop 8→6dp, card marginTop 10→8dp and
  padding 16→12dp vertical, `summary_box` marginTop 18→10dp and padding 14→10dp, `txt_summary_lines`
  15→14sp, `txt_summary_total` 21→20sp with marginTop 8→6dp, outer/sheet top padding 18→14 / 12→10dp.
  All IDs, texts, styles, chip tap sizes (48dp) and scrollability are unchanged.
  Measured on device (1080×2340 @450dpi): `txt_summary_total` bounds [145,1774][935,1850] (76px ≈
  27dp tall, all glyphs rendered) vs NestedScrollView bottom y=1980 → 130px (46dp) below the total,
  36dp clearance below the summary box.

## v1.1.2 fixes (versionCode 4)

Three UI glitches reported from v1.1.1 device screenshots. No ID, contract text, dependency,
permission or other v1.1/v1.1.1 behaviour changed.

- **Active bottom-nav icon invisible (amber-on-amber).** `activity_main.xml` pointed both
  `app:itemIconTint` and `app:itemTextColor` at `color/nav_item_tint.xml` (checked → amber), so the
  checked icon was amber on the amber `Widget.Bojjis.NavIndicator` pill. Added
  `color/nav_icon_tint.xml` (`state_checked` → `menu_red_bar #65100D`, default → `cream #FBF4E8`)
  and set `app:itemIconTint="@color/nav_icon_tint"`; `app:itemTextColor` stays on
  `nav_item_tint` so the active label stays amber. Indicator style unchanged (64×32dp pill, 24dp
  icon fits inside — no clipping).
  Device check (1080×2340 @450dpi, Menu/Order/Contact active in turn): pill bbox 180×76px with
  1879 / 2592 / 1363 dark (#65100D-ish) glyph pixels inside it (0 cream pixels), inactive icons
  1205–1880 cream pixels, 0 amber pixels; labels amber when active, cream when inactive.
- **Fried Rice title wrapped mid-Korean-word + ₱100 each pill covered the title.**
  `section_menu.xml` `card_rice`: the band `FrameLayout` now carries `bg_band_amber_top`
  (padding 14dp L/R, 26dp top, 10dp bottom); `txt_rice_title` is an
  `androidx.appcompat.widget.AppCompatTextView`, `match_parent` × `wrap_content`, `maxLines="1"`,
  `gravity="center"`, no padding, `app:autoSizeTextType="uniform"` 12–19sp (step 1sp), same exact
  text `Fried Rice Kimchi (김치볶음밥)`, `sans-serif-black` bold 19sp `heading_red`. `txt_rice_price`
  moved out of the band to the card wrapper `FrameLayout` **after** the `bg_card_border` overlay
  view (so the ink border no longer draws across the pill), `top|end`, 12dp end margin,
  `translationY="-12dp"`, same pill (padding 12/6/12/6, 14sp bold). Card wrapper + band gained
  `clipChildren="false"` so the pill can overhang the card's top edge. No newline/ellipsis:
  the string is unchanged.
  Device check: `txt_rice_title` bounds [106,701][974,774] → 868×73px = one line at 19sp (glyph
  rows 716–767, single band; glyph width 698px of 868 available → autosize stayed at 19sp, no
  ellipsis, glyph centre x=539.5). `txt_rice_price` drawn bbox 722,594–978,680 (257×87px)
  → 36px clear of the first title glyph row (716) and 20px clear of the title view top (701);
  bounds do not intersect.
- **Menu header not centred (brand x72–588 cx=330, OUR MENU row cx=426 vs emblem cx=540).**
  The cream sheet `LinearLayout` in `section_menu.xml` had no gravity and `txt_brand` / the OUR
  MENU row were `wrap_content` without `layout_gravity`. Added
  `android:gravity="center_horizontal"` on the sheet and
  `android:layout_gravity="center_horizontal"` on `txt_brand` and the OUR MENU heading row.
  Device check: emblem `img_logo` cx=539, `txt_brand` bounds [275,483][804,595] cx=539.5, OUR
  MENU row parent bounds [177,618][902,720] cx=539.5 (all within ±1px of screen centre 540;
  taglines unchanged at [67..399] / [680..1013]).

Verification (device R5CX52F15BX, SM-A556E, 1080×2340 @450dpi):
- `./gradlew --no-daemon testDebugUnitTest assembleDebug` → BUILD SUCCESSFUL, 10/10 unit tests.
- `aapt dump badging app-debug.apk` → `versionCode='4' versionName='1.1.2'` (APK 7,879,109 bytes).
- installed: `dumpsys package` → `versionName=1.1.2 versionCode=4`.
- Maestro 2.12.1 `maestro --udid R5CX52F15BX test qa/.maestro/flows` → 6/6 Flows Passed (2m 24s).
- evidence (screenshots + uiautomator dumps + PIL scripts):
  `C:/Users/Trackerteer-L7/AppData/Local/hermes/cache/scratch/v112/`.
