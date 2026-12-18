# Bojji's Kimchi — App Design Spec (from the attached menu artwork)

Reference artwork: `design/reference-menu.jpg` (the printed menu / tarpaulin).
Goal: apply the same visual design elements — palette, framed cream "menu sheet", card bands,
ribbon & price pills, circular food photos in rings, pastel topping tiles, ticket callout,
dark-crimson channel footer, chili + Korean lattice/cloud ornaments, display typography —
to the existing Android app (`com.bojjis.kimchi.app`) while keeping **all existing view IDs,
contract texts, order logic and behaviour unchanged** (QA flows depend on them).

## 1. Colour palette (sampled from the artwork)

| Token | Hex | Use |
|---|---|---|
| crimson | #9E241C | brand crimson (already in app) |
| crimson_mid | #B83222 | gradient / highlights |
| crimson_deep | #8C1F18 | sheet shadow, gradient end |
| menu_red_bar | #65100D | channel footer bar, bottom nav, status bar |
| heading_red | #6B1410 (deep ~#5E0D0A) | "OUR MENU", card titles on the cream sheet |
| ribbon_red | #B3231A | BEST SELLER ribbon, price pills (₱200 / ₱100 each) |
| amber | #E3A24A | tagline rules, accents |
| wheat_band | #F5DAAB | Kimchi card top band |
| orange_band | #E17A1D | Kimchi card photo band behind the circular photo |
| wheat_band_low | #F5D9AA | Kimchi card bottom band |
| amber_band | #F7C580 | Fried Rice card title band |
| sheet_cream | #FBF8EC | the big cream "menu sheet" + card bodies |
| card_cream | #FBF6EA | Fried Rice card body |
| ticket_cream | #F7E8C7 | callout ticket fill |
| tin_white | #FFF7EC | footer bar text & nav icons |
| ink | #241F1D | borders, body copy on cream |
| egg | #F4E39B | Egg topping tile |
| odeng | #A8D5C5 | Odeng topping tile |
| tteok | #F5C2CE | Tteokbokki topping tile |
| sausage | #D9CEF0 | Korean Sausage topping tile |
| outer_bg_top | #98281D | page background top |
| outer_bg_bottom | #66110E | page background bottom |

## 2. Design elements to reproduce

1. **Background (outside the sheet)** — deep crimson vertical gradient (#98281D → #9E241C → #66110E)
   with subtle ornamental accents tucked into the corners: an amber/gold Korean cloud/lattice
   motif top-right (and small lattice medallion top-left), gold lattice medallion bottom-right.
   Decorative only (alpha ~0.35–0.55), never behind readable text.
2. **Cream menu sheet** — the Menu tab content sits on a large rounded cream sheet
   (bg #FBF8EC, corner radius ~24dp, 3dp ink border, soft offset shadow). Order & Contact tabs
   also live on cream sheets for consistency.
3. **Header** — centred circular brand emblem (`logo_square`, circular crop, ink ring + cream inner
   ring, slightly overlapping the top sheet edge); left and right taglines
   "AUTHENTIC KOREAN KIMCHI" / "HANDMADE • TRADITIONAL RECIPE" set in ink dark
   (`#3A322E`) with gold rule lines above/below each (like the artwork's flanking banners).
4. **Section heading** — "OUR MENU" large, bold, display sans (`sans-serif-black`), colour deep
   crimson (#5E0D0A), flanked by red chili-pepper vector graphics (replace 🌶️ emoji), optional
   small hangul "메뉴". A large chili accent may sit at the sheet's top-right.
5. **Kimchi card** — ink 3dp border, radius ~22dp; three stacked bands:
   - wheat title band (#F5DAAB) with "Kimchi (김치)" in deep crimson bold (text id `txt_kimchi_title`);
   - orange band (#E17A1D) containing the circular kimchi photo (`img_kimchi`) in a ring:
     dark brown/ink outer ring (~4dp) + thin cream inner ring; red notched **ribbon** reading
     "BEST SELLER" (`badge_best_seller`) on the left over the band, and red price pill "₱200"
     (`txt_kimchi_price`) on the right overlapping the band edge; keep the note
     "Half-tub available for ₱100" (`txt_kimchi_note`) in ink-muted;
   - wheat low band (#F5D9AA) with the description (`txt_kimchi_desc`) centred, ink (#3A322E).
6. **Fried Rice card** — cream card body (#FBF6EA), ink border/radius; amber title band (#F7C580)
   with "Fried Rice Kimchi (김치볶음밥)" deep crimson bold (`txt_rice_title`) and the red price pill
   "₱100 each" (`txt_rice_price`) overlapping the band's top-right corner; description
   (`txt_rice_desc`) ink on cream; then a 2×2 grid of rounded pastel tiles (`topping_egg`,
   `topping_odeng`, `topping_tteok`, `topping_sausage`) — each tile: pastel fill, thin ink/soft
   border, radius ~14dp, **horizontal** layout = circular photo (~52–56dp, white ring + ink
   outline) on the left, stacked Name (bold ink) + "₱100" (ink-muted bold) on the right.
   Visible texts unchanged: "Egg", "Odeng (Fishcake)", "Tteokbokki (Ricecake)", "Korean Sausage",
   "₱100".
7. **Ticket callout** — "ADD ₱25 FOR ADDITIONAL TOPPINGS!" (`txt_toppings_callout`) on a cream-tan
   ticket (#F7E8C7) with a double dark-crimson outline and notched/chamfered corners (ticket shape,
   can be a vector/layer drawable); "+" marks in deep crimson (#5E0D0A) on both sides.
8. **Channel footer bar** — the artwork's bottom strip: dark crimson (#65100D) bar with a top ink/gold
   rule, three items in cream text with circular outline icons: globe/FB "facebook.com/bojikimchi",
   Messenger "Msg us: m.me/bojikimchi", phone "SMS: 09614724006". Apply this treatment to the
   Contact tab channel rows (keep ids `link_facebook`, `link_messenger`, `link_sms` and the same
   visible texts) and add the compact bar variant (or a slim footer accent) at the bottom of the
   Menu sheet. `txt_footer` stays "© {year} Bojji's Kimchi · Handmade with ♥".
9. **Bottom navigation** — dark crimson bar (#65100D), cream/gold icons & labels, amber/gold active
   indicator pill; selected tab tinted amber (#E3A24A). Status/nav bars #65100D.
10. **Order tab** — keep the same cream-sheet + ink-border language: "Quick Order" title in deep
    crimson, amber rules, chips styled like the pastel/menu tile palette (dish chips cream with ink
    border; selected dish crimson with white text; extras use their pastel colours when checked),
    quantity pill buttons, summary in a ticket-style cream box (#F7E8C7, ink border) with
    "Total: ₱…" in deep crimson bold, primary actions crimson with ink border (Send via Messenger
    / Copy order), secondary actions cream/outline. Keep every id and text.
11. **Typography** — display: `sans-serif-black`; body: default sans bold/regular. Keep text sizes
    readable (title ≥ 19sp, body 13–15sp) and existing line spacing.

## 3. Hard constraints (must not break)

- Preserve **every existing view ID** used by `qa/.maestro/flows/*.yaml` and the unit tests:
  img_logo, txt_brand, txt_tagline_top, txt_tagline_bottom, txt_menu_heading, txt_menu_hangul,
  card_kimchi, img_kimchi, badge_best_seller, txt_kimchi_title, txt_kimchi_price, txt_kimchi_note,
  txt_kimchi_desc, card_rice, txt_rice_title, txt_rice_price, txt_rice_desc,
  topping_egg, topping_odeng, topping_tteok, topping_sausage,
  txt_toppings_callout, chip_dish_kimchi, chip_dish_egg, chip_dish_odeng, chip_dish_tteok,
  chip_dish_sausage, chip_extra_egg, chip_extra_odeng, chip_extra_tteok, chip_extra_sausage,
  btn_qty_minus, txt_qty, btn_qty_plus, txt_summary_lines, txt_summary_total,
  btn_copy_order, btn_open_messenger, btn_open_sms, btn_share_order,
  link_facebook, link_messenger, link_sms, txt_footer, bottom_nav, nav_menu, nav_order, nav_contact.
- Preserve **every visible contract text** exactly (prices, names, descriptions, callout, toast
  "Copied to clipboard!", footer text, nav labels "Menu"/"Order"/"Contact", quick-order labels).
- No logic/behaviour changes; no new permissions or dependencies; unit tests must still pass.
- Content must remain scrollable with `NestedScrollView`; no clipped text; min touch target 48dp
  for buttons/chips.
- Performance: vector drawables only for ornaments/icons (no large bitmaps beyond existing photos).

## 4. Acceptance checklist for QA (visual parity)

- [ ] Background shows deep-crimson gradient + visible corner ornaments (cloud top-right, lattice bottom-right / top-left) outside the cream sheet.
- [ ] Menu tab is a cream rounded sheet with ink border; header emblem circular with ring; taglines flanked by gold rules.
- [ ] "OUR MENU" is deep crimson on cream, flanked by red chili graphics.
- [ ] Kimchi card: wheat → orange → wheat bands, circular photo with ring, red notched BEST SELLER ribbon, red ₱200 pill, description on bottom band.
- [ ] Fried Rice card: amber title band, red ₱100 each pill overlapping top-right, cream body, 2×2 pastel tiles with horizontal photo+name/price layout, each ₱100.
- [ ] Ticket callout with double border & notches; text + "+" marks in deep crimson.
- [ ] Channel footer bar dark crimson with 3 cream icon items (Contact tab, and Menu sheet bottom accent).
- [ ] Bottom nav dark crimson with cream/amber icons; selected tab amber.
- [ ] Order & Contact tabs use the same cream-sheet/ink/ticket language; all ids/texts intact.
- [ ] All 6 Maestro flows still pass; screenshots captured.
