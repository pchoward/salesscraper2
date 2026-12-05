# Codex backlog: November 7, 2026

Work for Codex while Claude's usage is low. Do the tasks in order, one PR each, with green checks before review. The owner merges.

**Read first:**
- `docs/menu-wireframe.md`: the menu map and its rules. Change the wireframe first, then the code.
- `docs/codex-sidebar-and-my-stuff.md`: tasks 1 and 2 below.

**Keep unchanged everywhere:**
- URL parameter names
- `localStorage` keys
- the saved-view format
- stored data files (`previous_data.json`, `price_history.json`)
- `sports/headings.py` (Claude's)

**Tests:** `python -m unittest` and the browser checks in `ci/` (pattern: `ci/check_category_navigation.cjs`). New Python test files go in the `_config.yml` exclude list.

---

## 1. Sidebar ends at Price
See `docs/codex-sidebar-and-my-stuff.md`, Part A.

## 2. "My stuff" header menu
See `docs/codex-sidebar-and-my-stuff.md`, Part B.

## 3. Coverage on every filter (all four sports)
**Goal:** a filter shows how much of the heading it can see. Deals without a value never vanish silently.

- **Section header:** each spec section shows "known for N of M" whenever N < M. N is the deals in the current heading with that spec; M is all deals in the heading.
  - Skate sections are built in `page.py` (`_gated`, `_section`).
  - BMX, Ski and MTB sections are built in `sports/facets.py` `sidebar()` and `previews/sport-filters.js`.
- **"Not listed" chip:** add one to each spec section. It selects deals with no value. URL value `none`, e.g. `ski_waist=none`.
- **Visibility by coverage, per heading, recomputed when the heading changes:**
  - 25% or more: shown.
  - 10–25%: moved into the "More" section from task 1.
  - Under 10%: hidden.
- **Done when:**
  - Ski Skis shows Waist under More, labelled "known for 121 of 541" (numbers vary by scrape).
  - Turn radius (3%) isn't shown.
  - A link that sets a hidden filter still works, and opens that section.

## 4. Type chips above the results, and the menu's second line
**Goal:** inside a heading, the types are one tap away (wireframe: "Types").

- **Chip row:** one row of chips above the results, built from fields that already exist.
  - BMX: `technical_specs.kind` (Hubs, Rims, Pegs, Grips, Sprockets…).
  - Ski Skis and Boots: `ski_type`.
  - Protection on every sport: `protects` (Knees, Elbows…).
  - MTB Drivetrain, Brakes, Cockpit and Suspension: map `product_type`. The mapping is in the wireframe's MTB column. Put it in `sports/mtb/facets.py` as `TYPE_CHIPS = {"Shifters": [regex…], …}`.
  - Skate Grip, Hardware & Tools: product type (Grip tape, Hardware, Bushings, Tools & wax).
- **No type, no chip:** deals without a type only show under "All".
- **Menu panel:** the same types appear as a second line under each heading in the category panel (`navigation/navigation.js`, `#categoryChoices`). Read them from `navigation/<sport>-categories.json`; add a `types: [{name, count}]` field in `previews/publish.py` `CategoryParser`.
- **URL:** `type=<heading>&kind=<type>`. Add `kind` to `decodeQuery`/`encodeQuery`.

## 5. Skate specs from names: deck shape, wheel profile, shoe top
Skate's spec parsing lives in `page.py`: `wheel_specs`, `truck_specs`, and the Decks section builders.

- **Decks:** add a Shape filter: Popsicle (default only when the name says so), Shaped, Twin, Cruiser-shaped, Fish/Egg. Read words like "shaped", "egg", "fish", "twin tail", "old school".
- **Wheels:** add Profile (Conical, Radial, Classic, Lock-in, Conical Full) and Surface (Smooth, Treaded).
  - Spitfire names say "Conical Full", "Radial", "Classic"; Bones names say "V1"–"V6".
  - Wheels already has a `shape` field: extend it rather than duplicating.
- **Shoes:** add Top (Low, Mid, High) from names ("Dunk Low", "Hi", "Mid").
- **Coverage:** report it in the PR body as N of M per filter.

## 6. Hide same-price duplicates of one product from one store pair
Cambria and Colorado Cyclist (MTB) often list the same item at the same price, because they share a feed.

- **Card:** in cross-store groups (`matching.py` `cross_store_groups`, shown by `page.py` `_compare_section`), when two offers in a group have the same price and the same name after normalising, show one card that says "Cambria · Colorado Cyclist $X". Don't show two cards.
- **Data:** don't remove either offer, only merge the display.
- **Test:** a group with two equal offers renders one card with both store names.

## 7. Search knows the new headings and specs
`search/search.js` (SYNONYMS, `preferText`) and `page.js` (`technicalSearchWords`).

- **Headings and specs:**
  - "goggles", "gloves" and "helmet" open or prefer those headings on every sport.
  - "12 speed" / "12-speed" / "12sp" matches Speed 12-speed.
  - "exo", "doubledown" and "dd" match tire casing.
  - "tubeless" / "tr" matches Tubeless.
  - "low bridge", "otg" and "bonus lens" match the goggle filters.
  - "lv", "mv" and "hv" match boot last.
- **Tests:** add cases to `test/*.test.js` (`node --test test/*.test.js`).

## 8. Phone pass, all four sports at 390 px
- **Screenshots:** every heading's results, sidebar drawer and category panel on each sport. Use the existing `ci/smoke.mjs` setup.
- **Fix:** anything clipped, overlapping or scrolling sideways.
- **PR:** list what was fixed, with before/after screenshots.

## 9. Keep the wireframe current
After tasks 3–5 land, update `docs/menu-wireframe.html`:
- filters with their coverage
- the new type chips
- the new Skate filters

Then tell the owner the page needs republishing. Claude republishes the artifact from that file.

## 10. Trucks: one "Fits deck" filter that keeps each brand's own sizes
Owner, 2026-11-07: "I kept seeing 151 and thought we didn't have anything bigger."

**The problem:** today's Truck Size filter (`page.py` `truck_specs`, Trucks sections) mixes four systems in one list:
- Independent numbers: 129–151
- Ace numbers: 33–66
- Venture numbers: 5.6
- axle widths in inches: 7.75–11.0

It also misreads names. 55 of 77 trucks get a size. The other 22 are mostly unparsed, not unnamed:
- "Independent 166 Stage 4" is rejected.
- "Reynolds 159 (8.75")" keeps only 8.75.

Checked by Codex, 2026-11-07.

**Split of work:**
- **Claude (extraction):** truck records carry no variant or option data today. Claude adds per-variant truck offers at scrape time: size option, availability and price, like decks' `spec_offers`. It's a separate PR, and the variant part of this task needs it first.
- **Codex:** parsing, the size table and the UI below, built on the names now and on `spec_offers` once they exist.

**What to build:**
1. **Size table.** `TRUCK_SIZES` maps a brand's size to the deck widths it fits (one or two widths):
   - Independent: 109, 129, 139, 144, 149, 151, 159, 166, 169, 215
   - Ace: 00, 11, 22, 33, 44, 55, 60, 66, 77, 80
   - Venture: 5.0, 5.2, 5.6, 5.8, 6.1
   - Thunder: 143, 145, 147, 148, 149, 151, 161
   - Krux, Royal, Tensor and Slappy where their charts give one

   Take the widths from each brand's own published size chart (cite the URL in a comment), not from memory.
   - Map per **product family** where the brand's chart differs by family (e.g. Indy Stage 11 vs Stage 4 or Mid; Thunder Team vs Hollow Lights).
   - A size that spans two widths (e.g. Indy 159) matches both.
   - An unverified size stays unmapped and keeps showing its native number. Don't guess.
2. **Reading sizes.**
   - Read the brand size from the name. Accept 159, 166, 169 and 215.
   - When both a brand number and inches are printed ("159 (8.75")"), keep both: the brand number as the native size, the inches as a cross-check.
   - Once Claude's `spec_offers` land, read variant sizes too.
   - **The variant's fit, stock and displayed price must all come from the same offer,** as decks already do with `spec_offers`.
3. **Sidebar.** One section, **"Fits deck"**, using the deck-width bands:
   - The bands are 7.75 · 8.0 · 8.25 · 8.5 · 8.75 · 9.0 · 9.5+.
   - Each chip lists the brand sizes it covers in small text, e.g. "8.5"  Indy 149 · Ace 55 · Venture 5.8".
4. **Brand row.** A second row, **brand sizes**, appears only when exactly one brand is selected:
   - Independent: 129 · 139 · 144 · 149 · 159 · 166 · 169 · 215
   - Ace: 33 · 44 · 55 · 60 · 66 · 77
5. **Cards.** Show the native size and the fit, e.g. "Independent Stage 11 · 159 (fits ~8.75–9.0")".
6. **Search.** "indy 159", "ace 66" and "9.0 trucks" all find the right trucks.
7. **URL.**
   - Keep `trucksize` with its **exact old matching**, so an old link shows the same trucks it did. Don't silently broaden it into a fit band.
   - Add `truckfit` for the bands and `trucknative` for the brand row.
8. **PR body.** Coverage before and after: trucks with a size went from 55 of 77 to ?.

**Tests:**
- Name parsing: 166, "159 (8.75")", Ace 66, Venture 5.8.
- Variant-only sizes.
- One band chip lists the right brand sizes.
- The brand row only appears with a single brand selected.

## 11. Picking a category from the top menu starts a fresh browse
**Reported by the owner, 2026-11-11 (BMX).** They filtered Protection by Protects: Wrists and Elbows, then picked Seats & Posts from the top menu, then a brand.
- The page showed `BMX / Seats & Posts / supacaz / Wrists / Elbows`: the protection picks rode along into Seats & Posts.
- Reopening the top menu, categories with no matches under those leftover filters were greyed out. Everything was available again only after clearing the filters by hand.

**Cause:** `navigation/navigation.js`, `refreshCategories()`. For the current sport, a menu choice calls `original.click()` on the page's own category button. That swaps only the category and keeps every other filter. The menu's counts and disabled states come from that button's `data-count`, which reflects the leftover filters.

**Wanted:**
- **A top-menu pick resets the browse:**
  - Clear every filter except the sport: brand, store, price, spec and protection picks, and search.
  - The result is the same view as following the category's link fresh (`?type=<slug>`).
  - The page's own category buttons in the sidebar keep today's behaviour (narrow within the current filters).
- **Menu counts are each category's full count,** never zero because of filters the user is about to leave. A category with stock is never greyed out in the top menu.
- **Leftover picks can't hide or decorate results.** If a filter can't apply to the current category (Protects on Seats & Posts), the URL keeps it for old links, but it's left out of the active chips and breadcrumbs.
- **Back** returns to the filtered view the user came from, as today.

**Keep unchanged:** URL parameter names, saved views and `localStorage` keys. Old links with mixed filters must still open.

**Tests:** extend `ci/check_category_navigation.cjs`:
- Filter BMX Protection by Protects: Wrists.
- Pick Seats & Posts from the top menu.
- Check that the breadcrumbs read `BMX / Seats & Posts`, no Protects chip is shown, the result count equals the category's full count, and no top-menu category with items is disabled.
- Press Back and check that the Protection view with Wrists returns.

## 12. Phone filters: a full-screen sheet with a "Show N deals" button
**Owner, 2026-11-12, on an iPhone (390 px).** They compared our Skate › Wheels view with Tactics' skateboard wheels page and want ours to work like Tactics. This makes task 8 concrete for the results view and the filters; do it first.

**What Tactics does well:**
- The landing view is the title, the result count and one large **Filters** button, then products.
- **Filters open full screen.** A sticky bar at the top has a back arrow and **"Apply 139 Results"** with the live count; tapping it closes the filters.
- Brands show the top few plus **"More Brands +"**. Sizes are a grid of tappable chips.

**What ours does now (same width):**
- **Bug: the sort row overlaps.** "Group across stores" sits on top of the `% off` sort box (the right part of the box is covered).
- The filter drawer covers about 90% of the width, so the page shows behind it and the header stays above it. There's no "show results" button: the only way out is ✕, and the result count isn't visible while filtering.
- Before the first deal card there are seven rows: site header, search, Deals/Track/Insights/Subscribe, sport tabs and category, stores, breadcrumbs, the New/Price drops/Hit lowest/Disappeared tabs, count, sort and filters, chips. Cards start about 60% down the first screen; Tactics' start about halfway.

**Wanted, at phone widths only (≤ 640 px). Desktop is unchanged:**
1. **Full-screen filter sheet.** It covers the whole viewport, header included, and the page behind it doesn't scroll.
   - **Top bar (sticky):** a back/close control on the left, the title "Filters", and **Clear all** on the right.
   - **Bottom bar (sticky, thumb reach):** a full-width button **"Show 73 deals"** with the live count, updating as filters change ("Show 0 deals" disabled, with a hint to clear a filter). Tapping it closes the sheet and scrolls to the first card.
   - Filters keep applying live as today; the button just closes the sheet. Back (browser or swipe) closes the sheet and doesn't leave the page.
2. **Inside the sheet:**
   - Sections stay collapsible. The first two sections open by default, plus any section with an active pick.
   - **Brand:** keep the search box and counts, but show the top 8 by count, then **"More brands (N) +"**. Active brands always show.
   - Chip sections (wheel diameter, deck width, sizes) wrap in a grid with 44 px tap targets.
3. **Sort row.** Put **Sort** and **Group across stores** on separate lines, or move "Group across stores" into the sort menu as an option. Nothing may overlap at 320–430 px.
4. **One clear Filters button** in the results bar: full width or prominent, showing the active count ("Filters · 1").
5. **Card names: three lines on phones.** Names are clamped to two lines today. At 390 px, two different TGM wheels, "Satori Skateboard Wheels 52mm Brian Delatorre …", both cut off at "Brian…" and look like duplicates. On phones, clamp the name to 3 lines and show the full name as the link's `title`/accessible name. Desktop stays at its current clamp.
6. **Less chrome above the cards (optional; owner to approve in the PR screenshots).** On phones, the New/Price drops/Hit lowest/Disappeared tabs can collapse into one "All deals ▾" picker, and the stores row can move into the filter sheet under **Store**.

**Keep unchanged:** URL parameters, saved views, `localStorage` keys, and filter behaviour and counts (this is layout only). Desktop layout stays as it is.

**Tests:**
- Extend the phone checks in `ci/` (pattern: `ci/check_category_navigation.cjs`) at 390 × 844 and 320 × 640:
  - Open Skate › Wheels; the sort box and "Group across stores" don't overlap (bounding boxes).
  - Open Filters; the sheet fills the viewport and the page behind it doesn't scroll.
  - Pick a brand; the button count matches the results count after closing.
  - "Show N deals" closes the sheet; browser Back from the open sheet closes it and stays on the page.
  - A card name longer than two lines shows three lines at 390 px.
- Run on all four sports.
- **PR:** before/after phone screenshots of Skate › Wheels results, the open sheet, and the BMX and Ski equivalents.

## 13. Live search across Shopify shops ("More deals from other shops")
See `docs/live-search-catalog.md`: a Worker route that calls Shopify's Global Catalog when a shopper searches, plus a results section below our own search results, with only marked-down items, Shopify's attribution kept and a 10-minute cache at most. **Nothing from it is stored in our catalog.** It's behind a flag that stays off until the owner deploys the Worker and creates a Catalog API client. Promoted placements (paid) are out unless the owner asks.

## 14. Intermittent "child.dealRows is not a function" (flaky browser check)
**Seen:** the PR browser checks fail now and then with `TypeError: child.dealRows is not a function` under "No browser errors". It hits a different sport and width each time: Ski at 390 px on PR 281 (2026-11-12); earlier PRs too. A re-run usually passes. Nothing in the PR's change is involved, so it blocks unrelated PRs.

**Where:** `navigation/navigation.js` `registerCategories(source, child)` calls `child.dealRows()` and `child.typeSlug()` straight away. Those are top-level functions in `page.js`, inlined at the end of the catalog page. `navigation/skate-bridge.js` `mountCategories()` calls `registerCategories` on DOMContentLoaded, or at once when the bridge script (added dynamically in the page `<head>`) runs after parsing. Likely causes to check:
- the bridge running before `page.js` has defined those functions; or
- `child` being a WindowProxy for an iframe that has already started loading another sport's catalog (quick tab switches), so its globals aren't there yet.

**Wanted:**
- No page error in any order of loading. If `child.dealRows`/`child.typeSlug` aren't functions yet, wait for the catalog to say it's ready (an event or a flag `page.js` sets once its functions exist) and register then. Don't swallow the error and leave the menu empty.
- A registration from an iframe that has since moved to another sport is ignored.
- Menu counts and behaviour unchanged. URL parameters, saved views and `localStorage` keys unchanged.
- Keep `previews/navigation.js` and `previews/skate-bridge.js` in step if they're still copies.

**Tests:**
- A check in `ci/` that loads the shell with the bridge delayed or run early (for example, by stalling `page.js` or firing `registerCategories` before it) and asserts no page errors and correct menu counts.
- A check that switches sport tabs quickly (Skate → Ski → MTB within a second) at 390 px and asserts no page errors.
- Run the full browser checks three times in the PR; all green.

## 15. Skate › Packs opens Decks (owner, 2026-11-14)
**Seen:** on the Skate tab, picking **Packs** from the menu opens Decks. The Skate catalog has about 500 pack listings (`data-part="Packs"`); BMX, Ski and MTB open their Packs fine.

**Cause:** the menu link is `?sport=skate&type=packs`. In `page.js`, `slugType()` turns `type` back into a heading with a fixed map (deck, wheel, truck, bearing, sneaker, accessory, complete, protection, helmet). `packs` isn't in it, and Skate has no `SPORT_SETTINGS.parts` for `sportPartForSlug()` to fall back on. So the part stays `DEFAULT_PART` (Decks). `typeSlug("Packs")` already writes `packs` (through `nameSlug`).

**Fix:**
- In `slugType()`'s map, add `pack: "Packs"` and `packs: "Packs"`.
- In `typeSlug()`'s map, add `Packs: "packs"`, so the written slug stays what links already use.
- Check each Skate heading in `page.py` `PART_ORDER` the same way, and make sure every one round-trips through `typeSlug` and `slugType`. Any new Skate heading should work without another map entry: falling back to `nameSlug` over the Skate part list would do.

**Keep:** existing URLs (`type=deck`, `type=protection` and so on), saved views and `localStorage` keys unchanged.

**Tests:**
- A unit check that every Skate heading in `PART_ORDER` round-trips (`slugType(typeSlug(part)) === part`).
- A browser check that Skate › Packs from the menu shows pack cards and the "Packs" breadcrumb, on desktop and at 390 px.

## 16. Promo-code notice on each sport page (owner, 2026-11-19)
**Why:** some store sales are discount codes, not markdowns. Fanatik's Black Friday is "20% off eligible products with code 2026-BFCM-20 at checkout, until Dec 2". Product prices don't change, so no listing shows it. Claude's side (PR "Promo codes") detects these codes twice a day and saves them in **`promos.json`** at the repo root (`promos.py`, `promo-check.yml`). Both emails already show them.

**Data:** `promos.json` holds `{"updated": "2026-11-19", "promos": [...]}`. Each promo:
`{"store": "Fanatik", "code": "2026-BFCM-20", "percent": 20 | "amount": 25, "ends": "2026-12-02" or "", "url": "<the store page it was found on>", "sports": ["mtb"], "first_seen", "last_seen"}`.
Use `promos.for_sport(sport_id)` for a sport's list, and `promos.describe(promo, code=False)` for the wording ("20% off, until Dec 2"). Every field is validated in `promos.py`; no store wording is passed through.

**Wanted:**
- Embed the sport's promos in its page when it's built (`page.py`), like the other page data.
- Above the results, show a slim strip when there are any: **"Promo codes"**, then per store: the store name (linking to `url`), the offer, the code in a monospace chip with a **Copy** button, and "applied at checkout". Collapse to one line plus "+N more" past two codes. Hide codes whose `ends` has passed in the visitor's local date.
- Don't change any listing's price, count or sort; codes never change deal math.
- Phone: one line per code, wrapping cleanly at 320–390 px.
- Let a visitor dismiss a code. Use a **new** `localStorage` key, and keep existing keys, URL parameters and saved views unchanged.
- Add `promos.json` to `rebuild-page.yml`'s `paths`, so a promo update rebuilds the pages.

**Tests:**
- Python: embedding, and expired codes left out at build time.
- Browser checks (pattern: `ci/check_category_navigation.cjs`) on MTB with a fixture promo, desktop and 390 px:
  - the strip shows;
  - Copy puts the code on the clipboard;
  - dismiss persists across a reload;
  - no strip when there are no promos.

## 17. MTB Bikes: "All · E-MTB · Regular" chips at the top (owner, 2026-11-21)
**Why:** 81 of MTB's 205 bikes are e-bikes, mixed in with regular bikes. The owner wants them kept together under **Bikes**, with a filter **at the top** to split them.

**Data (done, Claude's PR "E-MTB filter"):**
- MTB bikes and frames carry the technical spec `power` = `"E-MTB"` or `"Regular"` (`sports/mtb/specs.py`).
- It's a facet field in `sports/mtb/facets.py`: `{"key": "power", "label": "Motor", "param": "mtb_motor", "categories": ("Bikes", "Frames")}`.
- So the shared spec filters already offer it in the sidebar as **Motor**, and the URL is `?sport=mtb&type=bikes&mtb_motor=E-MTB`.
- Values arrive with the next MTB scrape after merge.

**Wanted:**
- When MTB's **Bikes** (or **Frames**) is the active category, show a segmented chip row above the results: **All bikes · E-MTB · Regular**, each with its count.
- The chips drive the same `mtb_motor` filter as the sidebar's Motor facet: no second state, and the same URL parameter, so links and saved views work and match the sidebar.
- Hide the row when every listing has the same value, or when `power` is missing (before the first scrape with it).
- Phone: the row fits at 320–390 px and scrolls sideways if needed. Desktop layout otherwise unchanged.
- Optional, for the owner to approve in the PR screenshots: **E-MTB** and **Regular** links under **Bikes** in the MTB menu, pointing to the same URLs.

**Keep:** existing URL parameters, saved views and `localStorage` keys.

**Tests:** in the `ci/` pattern, using an MTB fixture with both kinds of bike:
- each chip's count matches the facet count;
- picking E-MTB shows only e-bikes, the URL holds `mtb_motor=E-MTB`, and the sidebar's Motor shows the same choice;
- Back restores All;
- desktop and 390 px.
## 18. Flaky MTB browser audit, and a stale summary after re-runs (owner, 2026-11-21)
**Seen:** the same MTB checks in `ci/audit_sports.cjs` fail on unrelated PRs: #293, #296 and #297 (2026-11-19 to 21), each at a different width (430, 768, 1024, 1440). A straight re-run usually passes.
- `mtb <width> Category, store, brand, search, sort and ranges`: **`locator.selectOption: Timeout 5000ms exceeded`** on `#sortSelect`. The select is found but isn't "visible and enabled" within 5 s.
- `mtb <width> Technical combinations and variant price oracle`: actual rows are a small subset of expected (on #297 at 1024: 1 row where the oracle wanted 10). This looks like a knock-on effect: the previous check timed out partway and left filters applied, and this one started from that state.
- Skate, BMX and Ski pass the same checks. MTB is the biggest catalog (about 4,300 rows after the 2026-11-19 scrapes), so a slow render or a busy main thread is the likely cause.

**Wanted:**
1. Find why `#sortSelect` on MTB isn't usable within 5 s: disabled during a re-render, covered, or the page still busy. Fix it in the page if the shopper sees it too (a sort box that can't be used for seconds is a real bug). Otherwise make the check wait for the page's own "ready" state instead of a fixed timeout.
2. Make each audit check start from a clean state (reload or reset the filters), so one failure can't leave filters applied for the next.
3. **Stale summary on re-run:** re-running only the failed browser groups (Actions "Re-run failed jobs") let every group pass, but "Preview build and browser checks" still failed. It read the earlier attempt's `audit-phone` result ("Fail / incomplete"). Only a full re-run clears it. Make the summary read the latest attempt's results.

**Tests:** run the full browser checks three times on one PR, all green. A re-run of only the failed jobs after a forced failure turns the summary green.

## 19. Sort Ski filter sections by the chosen heading (owner, 2026-11-21)
**Why:** Grok's `docs/filters-evo-model.md` gives each Ski heading its own filter order. Boots want Size, Gender, Flex, Last; Bindings want DIN, Brake, Gender. One `FIELDS` tuple can't do both.

**Data (done, Claude's PR "Ski filter order"):** each technical section wrapper in `#contextSpecs` (`<div data-technical-field="…">`) carries `data-rank="Skis:2 Boots:2 Bindings:3 …"`: its 1-based position on every heading that orders it (`sports/ski/facets.py` `ORDER`). Sections a heading doesn't rank have no entry for it. Other sports have no `data-rank`.

**Wanted:** in `page.js` `syncTypeSections`, after the `data-for` loop, reorder the `[data-technical-field]` children of `#contextSpecs` for the chosen `part`:
- sections with a rank for `part` first, ascending;
- then the rest in their built order (remember each section's built index once);
- on "all", and on any heading with no ranks, restore the built order;
- no `data-rank` anywhere: change nothing.

Brand stays first, as it is today. Open/closed state and counts are unchanged.

**Tests:** a browser check on Ski at desktop and 390 px:
- Boots shows Boot size (Mondo), Gender, Flex, Last width in that order;
- Bindings shows DIN, Brake width, Gender;
- Goggles shows Gender, then Frame size;
- All restores the built order;
- MTB and BMX order are unchanged.

## 20. Promo strip: sales with no code (owner, 2026-11-25)
**Why:** Skate Warehouse's Black Friday is "25% off shoes, clothing & accessories, 15% off decks, completes & parts", taken off in the cart with no code. The strip (task 16) shows codes only, so it's missing.

**Data (done, Claude's PR "Promo codes: sales applied with no code"):** `promos.json` can now hold an entry with `"code": ""` and `"auto": true`, plus `"tiers": [{"percent": 25, "on": "shoes, clothing & accessories"}, ...]` (`on` may be empty). `promos.describe(promo, code=False)` gives the full line ("25% off shoes, clothing & accessories, 15% off decks, completes & parts, until Dec 2"). `percent` holds the biggest tier, for the short form. At most one such entry per store. The emails already show them, with a "No code needed" chip.

**Wanted:** in `page.py` `_promo_strip`, stop skipping these entries:
- same row as a code offer, but no `<code>` and no Copy button; show a "No code needed" label in the code's place;
- `data-promo-id` stays `json.dumps([store, code])` (so `["SkateWarehouse", ""]`). Don't change the `shreddeals.promo-dismissed` key or its format; existing dismissals must keep working;
- the short form on phones: "Up to 25% off" when there are several tiers, else "25% off";
- the "applied at checkout" wording still fits.

**Tests:** extend `test_promos.py` `NoCodeTests.test_kept_with_the_codes_and_shown_in_emails` (it now asserts the strip is empty for a no-code entry) to the new markup, and a browser check at desktop and 390 px that Dismiss works on a no-code row and the copy button only appears on code rows.

## 21. Store links in Quick View and group rows: use the sale variant (owner, 2026-11-25)
**Why:** evo's Fox Racing PureVue Goggles were listed at $80.95 (a sale color), but the link opened the product page on Black/Clear at $159.95. A Shopify product page opens on its first variant, which often isn't the one on sale.

**Data and server-built links (done, Claude's PR "Store links open on the sale variant"):** Shopify listings now carry `link` (`<url>?variant=<id>`) when the page would open on another variant. `url` stays the listing's identity (history, watchlists, `data-url`, matching); don't change it. The page's catalog JSON items and matched-group offers include `link` only when it differs from `url`. The card link, the table's product link, the detail rows and the emails already use it (`page.py` `shop_href`).

**Wanted, `page.js`, `href`s only:**
- Quick View "Open product page" (`#drawerLink`): `item.link || item.url`.
- Group rows' "View at <store>" (`.group-store-link`): `offer.link || offer.url`. Carry `link` through the offer clean-up near `url: offer.url || ""` (around line 1718).
- Never use `link` for stars/watchlists, `dataset.url`, or any lookup.

**Tests:** a browser check that a listing with `link` opens it from Quick View and from its group row, and that one without `link` still opens `url`.

## 22. Cards: always "Was · Now" next to the percent; the average goes secondary (owner, 2026-11-25)
**Why:** a card shows the store's percent off (from its own "Was" price), but once a listing has 2+ tracked days at different prices, the comparison switches to our average. evo's Fox Racing PureVue Goggles read "↓49% · Average $74.20 / Now $80.95": the price is above the average, yet the card says 49% off, and the "Was" price ($159.95) the 49% comes from isn't shown. Owner: "always show Was … · Now … next to the percent … Move the average somewhere secondary."

**Today:** `page.py` `_card_price_stat` and `page.js` `paintOneCardStat` show "Average $X / Now $Y" when there are 2+ tracked days that aren't all one price, else "Was $X · Now $Y".

**Wanted:**
1. The price line is always "Was $<price_old> · Now $<price_new>" when the store gives a regular price. With none, show "Now $Y" alone, as today.
2. The average moves to a small secondary line under it, only when there are 2+ tracked days that aren't all one price: "Avg $74.20 (we've seen)". Same chart-window rule as today, so it still follows the 30/90/365 setting. With no average, show no line.
3. Change both places together (server-rendered card and `paintOneCardStat`) so the first paint and the repaint agree.
4. Card height stays stable. Keep the line's slot or match the current card height, so cards in a row still line up on desktop (8 columns) and phones.

**Wording:** "we've seen", never "all-time" or "market average" (`docs/publisher-facts.md`).

**Tests:** update the card-stat tests for the new markup. A browser check at 390 px and desktop that:
- a listing with moving history shows Was · Now plus the Avg line;
- a new listing shows Was · Now with no Avg line;
- changing the chart window updates the Avg line;
- card rows still line up.

## 23. Skate › Packs: a Size (liters) filter (owner, 2026-11-25)
**Added 2026-11-27:** a **Features** filter too, like Tactics' pack sidebar ("we want size and type and skateboard carrier ability"). Data (Claude's PR "Pack features"): each pack row's item may carry `pack_features`, a list in `sports/packs.py` `PACK_FEATURES` order: Skateboard straps, Water resistant, Hydration compatible, Waist strap, Chest strap. It comes from the Shopify feed's description, or from the product page read once per pack (Tactics, Skate Warehouse, CCS, Zumiez). A pack whose description wasn't read yet has none. Stamp it on the row as `data-packfeatures="Skateboard straps|Water resistant"`. The sidebar section **Features** takes multi-select chips with counts in that order; picking two shows packs with both. Add a new URL parameter `packfeat` to `skateQueryKeys`. BMX, Ski and MTB get it through the shared spec filters (`{sport}_packfeat`). **Order on Skate › Backpacks: Type, Size (liters), Features.**
**Added 2026-11-26:** a **Type** filter too (`sports/packs.py` `pack_type(name, product_type)`, values in `PACK_TYPES` order: Backpack, Hydration pack, Hip pack, Protector pack, Avalanche airbag pack, Parts & refills). It works like Size, with the URL parameter `packtype` and `data-packtype` on rows. Every pack has a type.
**Why:** "for all backpacks across all sports we should add size when it's available. Many are 28L, smaller or larger." BMX, Ski and MTB now have it through the shared spec filters. Skate's sidebar is built separately (`page.py` sections plus `page.js`), so Skate needs its own section.

**Data (done, Claude's PR "Packs: a Size filter on every sport"):** `sports/packs.py`:
- `volume_litres(name, description)` gives a pack's litres or `None`. The title wins; a reservoir ("with 3L reservoir") isn't counted; Osprey, CamelBak, EVOC, Deuter and Gregory name the litres in the model ("Sopris 32").
- `volume_size(litres)` gives one of `VOLUME_SIZES`: "Under 15L", "15–24L", "25–34L", "35L+".
- About half of Skate's packs state a size today; streetwear packs (Vans, Nike SB, Herschel) often don't.

**Wanted:**
- In `page.py`, compute the size for each Skate pack row (as for `protection_type`) and stamp it on the row, e.g. `data-packsize="25–34L"`.
- A "Size (liters)" sidebar section on Skate › Packs with count chips in `VOLUME_SIZES` order and multi-select, like Protection type. Rows without a size hide while a size is picked.
- A new URL parameter `packsize`, added to `skateQueryKeys`. Don't rename any existing parameter, and keep old saved views working.

**Tests:**
- A Python test that a pack row carries `data-packsize`.
- A browser check on Skate › Packs at desktop and 390 px: picking 25–34L shows only those packs; the URL gets `packsize`; a reload keeps the pick.

## 24. Type chips at the top of MTB and BMX parts headings (owner, 2026-11-26)
**Why:** MTB headings had more parts than products ("under Suspension you see more suspension parts than suspension"). Like Powers, Source and Circuit, spares now stay in their heading as their own type. The owner wants the main items first, with parts one tap away.

**Data (Claude's PRs "MTB: a Type inside each parts heading, and Tools & Care" and "BMX: spares get their own kind"):**
- **MTB:** every listing under Suspension, Wheels, Tires, Drivetrain, Brakes and Cockpit carries the spec `kind`. It's a sidebar facet in `sports/mtb/facets.py`: `{"key": "kind", "label": "Type", "param": "mtb_type", …}`, with `order` = `sports/mtb/kinds.VALUES`.
  - Example values for Suspension: Forks · Rear Shocks · Coil Springs · Fork Parts · Shock Parts.
  - Each heading's full list is `sports/mtb/kinds.ORDER[<store category>]`. Forks & Shocks is the Suspension heading.
- **BMX:** the existing Type filter (`bmx_kind`, formerly labelled "Product kind") gains Fork Parts, Crank Parts, Headset Parts, Stem Parts and Pedal Parts. Brakes splits into Brakes, Brake Kits, Brake Levers, Brake Cables, Brake Pads and Brake Parts.
- **Values are set when the page is built** (`sports/headings.py` `regroup`), on each offer's specs like any other facet. Nothing waits for a scrape.
- **New heading, Tools & Care,** on MTB and BMX, after the parts headings and before the gear. It needs no UI work beyond what any heading gets. Check its slug opens it, e.g. `?sport=mtb&type=tools-care`.

**Wanted:** the same pattern as task 17 (E-MTB chips).
- **The row:** when an MTB parts heading (Suspension, Wheels, Tires, Drivetrain, Brakes, Cockpit) or any BMX heading is active, show a chip row above the results. It reads **All · <each type in `order`>**, each with its count.
- **Main items lead:** values ending in "Parts", plus "Rim Tape & Valves" and "Tubeless & Repair", sit at the end of the row and look secondary (lighter, or after a divider).
- **One state:** the chips drive the existing facet (`mtb_type` / `bmx_kind`). There's no second state and no new URL parameter, so links and saved views work and match the sidebar.
- **When to hide:** hide the row when a heading has only one type.
- **Phone:** fits at 320–390 px and scrolls sideways if needed. Desktop layout otherwise unchanged.
- **Optional, for the owner to approve in the PR screenshots:** default each MTB parts heading to "main items" (everything except the parts values) on first open, with "All" one tap away.

**Keep:** existing URL parameters, saved views and `localStorage` keys. Task 4's general chip row can reuse this.

**Tests:** in the `ci/` pattern, with an MTB Suspension fixture (forks, shocks, fork parts):
- each chip's count matches the facet count;
- picking Forks shows only forks, the URL holds `mtb_type=Forks`, and the sidebar's Type shows the same;
- Back restores All;
- a BMX Brakes fixture shows Brake Kits · Levers · Cables · Pads · Brake Parts;
- desktop and 390 px.

## 25. Skate: the Packs heading reads "Backpacks" (owner, 2026-11-26)
**Why:** stores name the category "Backpacks" (Skate Warehouse "Backpacks + Bags", Exodus "Backpacks", Source BMX "Backpacks", evo "Backpacks"). Bike shops lead with hydration (Fanatik "Packs & Hydration"). The wireframe (`docs/menu-wireframe.md`, rule 2) now says Backpacks, or Packs & Hydration on MTB.

**Done (Claude's PR "Packs heading: Backpacks, or Packs & Hydration on MTB"):** Ski and BMX show **Backpacks** and MTB shows **Packs & Hydration**, through `sports/headings.py` (`PACKS_HEADING`, `_RENAMED`, `ALIASES` "packs"/"pack"). Stored data keeps the store category "Packs". `sports/facets.py` and the pack Size filter follow the new names.

**Wanted for Skate**, whose menu is built from `page.py` `PART_ORDER` and `page.js`:
- The menu, the chips and the heading show **Backpacks** for the store category `Packs`. Stored data, `data-part` values used for filtering, and alerts stay `Packs`.
- `?type=packs` and `?type=pack` keep opening it (`page.js` slug map near `pack: "Packs"`, `typeSlug`; `query_state.py`). A new `?type=backpacks` opens it too. Saved views and the `localStorage` format don't change.
- The navigation categories JSON (`navigation/skate-categories.json`, built from the page) shows "Backpacks".

**Tests:**
- Python: Skate's menu lists Backpacks and no longer Packs; `?type=packs` decodes to it.
- A browser check: an old `?type=packs` link and a saved view with Packs both open Backpacks at desktop and 390 px.

## 26. Promo strip: show every sale, none folded away (owner, 2026-11-26)
**Why:** on desktop, when a sport has more than 2 offers, the strip (tasks 16 and 20) shows the first one and folds the rest behind "+N more" at the far right of the row. The owner didn't see Skate Warehouse's store-wide Black Friday sale until finding that button: "no need to hide those, they are all important… I want to see all sales there." The emails list every offer; the pages should too.

**Today (2026-11-26):** Skate has 3 offers (CCS, Deathgear, Skate Warehouse), BMX 3, Ski 2, MTB 2. Black Friday week can bring more.

**Wanted (`page.py` `_promo_strip`, `page.js` `initPromoStrip`, CSS):**
1. **Every active offer is visible on every width, with nothing folded.** Remove the "+N more" / "Show less" / "Details" collapse.
   - Desktop: offers wrap onto more lines as needed.
   - Phones: one compact row per offer (store, offer, code or "No code needed", Copy, Dismiss), stacked.
2. **Order:** store-wide sales with no code first (they apply without doing anything), then code offers. Within each group, the biggest percent first, then store A–Z.
3. **Dismiss still works per offer.** Keep the `shreddeals.promo-dismissed` key and its `[store, code]` format, so earlier dismissals stay dismissed. Expired offers (`data-ends`) still hide.
4. Keep it compact. One offer per line on desktop is fine. The strip shouldn't push the first row of deals below the fold on a 1366×768 screen with 4 offers. If it would, use two columns rather than hiding any.

**Data:** unchanged (`promos.json`, `promos.describe`).

**Tests:**
- Update `test_promos.py` and the strip's browser checks for the removed collapse.
- A browser check at 1366 px, 1920 px and 390 px with 4 offers: all 4 are visible without clicking; Dismiss on one leaves 3; a reload keeps that dismissal.

## 27. Promo strip as one row of compact chips (owner, 2026-11-26)
**Supersedes the layout in task 26** (its "nothing folded behind +N more" goal stays). If 26 isn't built yet, build this instead.

**Why:** the strip (tasks 16, 20, 26) is a grid of uneven boxes. Skate Warehouse's tiered sale wraps to three lines while CCS's code takes one, so the spacing is jagged and the first row of deals is pushed down the page (owner's screenshot, Skate, 2026-11-26: four offers take about 90 px on desktop).

**Wanted (`page.py` `_promo_strip`, `page.js` `initPromoStrip`, CSS):**
1. **One horizontal row of chips**, directly above the cards. It scrolls sideways (`overflow-x: auto; white-space: nowrap`, scroll-snap per chip), the same on desktop and phones. Each chip is one line:
   - Code offer: `CCS · 20% off · [BFCM26] ×`
   - No-code sale: `SkateWarehouse · Up to 25% off · No code ⓘ ×`
   - Headline: "Up to N% off" when `tiers` has more than one entry, else "N% off" (or "$N off" from `amount`). `percent` already holds the biggest tier.
   - Store name links to the promo's `url`, as now.
2. **The code chip copies on click.** Remove the separate Copy button. The code is the button (`<button>` holding a `<code>`, `aria-label="Copy code BFCM26"`). On click, show a short "Copied!" tooltip for about 1.5 s, and announce it through an `aria-live="polite"` region.
3. **Details go in a popover.** Put the full `promos.describe(promo, code=False)` line plus "applied at checkout" behind an `ⓘ` button on the chip, e.g. "25% off shoes, clothing & accessories, 15% off decks, completes & parts · Until Dec 2 · Applied at checkout". It opens on hover and focus on desktop and on tap on phones; Esc closes it. Show it only when it adds something beyond the headline (tiers, `reach`, or an end date).
4. **Dismiss becomes a subtle `×`** at the chip's right end (`aria-label="Hide CCS offer"`). Keep the `shreddeals.promo-dismissed` key and its `[store, code]` format, so earlier dismissals stay.
5. **One toggle for the whole strip.** The label reads "Sales & promos (4)", followed by a "Hide ▴" / "Show ▾" button that collapses the row to just the label line. Store the choice under a **new** `localStorage` key (for example `shreddeals.promo-strip-collapsed`). Don't change existing keys, URL parameters or the saved-view format.
6. **Follow the store filter.** When the visitor's store filter (the `store` state in `query_state.py` and the STORES pills) names one or more stores, show only those stores' offers, and hide the strip when none have one. "All stores" shows every offer. Match on the store name (`data-store`) the same way cards do. Update live when the filter changes, with no reload.
7. **Nothing hidden by accident (task 26's point).** Order stays: no-code sales first, then codes, biggest percent first, then store A–Z. When chips overflow the row, show a right-edge fade and a small "→ N more" button that scrolls the row. On desktop, offers that fit must all be visible without scrolling.
8. **Look:** each chip has a 1px border in the card border colour, a light tint (amber for no-code sales, blue for codes), and the same radius as the cards. The code sits in a dashed-border monospace pill, so it reads as a coupon. Define the colours as tokens with dark-mode values, like the rest of `page.css`. The page doesn't use Tailwind, so translate the owner's `border-slate-200` / `bg-blue-50/60` / `border-dashed border-blue-400` into tokens. The strip should be one chip high (about 36–40 px plus the label) at every width.

**Data:** unchanged (`promos.json`, `promos.describe`). Expired offers (`data-ends`) still hide.

**Tests:**
- Update `test_promos.py` for the new markup (no Copy button; the code is a button; the `ⓘ` details hold the describe() line).
- Browser checks at 1366 px, 1920 px and 390 px with 4 fixture offers:
  - the strip is one row high;
  - clicking a code puts it on the clipboard and shows "Copied!";
  - the `ⓘ` popover shows the tiers and the end date;
  - `×` hides one offer and a reload keeps it hidden;
  - Hide collapses the strip and a reload keeps it collapsed;
  - picking a store with no offer hides the strip, and picking CCS shows only CCS;
  - the overflow cue appears when the chips don't fit at 390 px.

## 28. First impressions: real sport links, a tagline, link previews, no stale text (owner, 2026-11-28)
**Why:** an outside review of shreddeals.com read the pages without running JavaScript, the way link previews and search bots do. It found:
- the homepage's hidden "Coming soon / no catalog yet" section, whose wording ("Skate deals are available now while we add more sports") is out of date now that all four sports are live;
- sport tabs that exist only after JavaScript runs (`<div id="sportTabs">` is empty in the HTML, and the `<noscript>` offers only "Open SkateDeals");
- scaffolding text in the markup ("Loading catalog tools…", "Loading catalog…");
- nothing that says what the site is: no tagline, and no meta description or link-preview tags on any page. The Skate page's title still says **"SkateDeals | <date>"** (old name); Ski, MTB and BMX say "ShredDeals <Sport> | <date>".

**The owner wants to stay low-key for now.** Fix how the site reads to a first-time visitor and in a shared link, but add nothing that invites indexing: no sitemap, no structured data, no robots.txt changes.

**Wanted:**
1. **Sport tabs as real links.** `index.html` and each sport page carry the four sport tabs as plain `<a href>` links in the HTML (Skate → `sale_items_chart.html`, Ski → `ski/sale_items_chart.html`, and so on, relative to the page), with the current sport marked `aria-current="page"`. The existing JavaScript enhances them in place (same look, same behaviour, same URL parameters). Without JavaScript they still navigate.
2. **Remove the stale "Coming soon" section** (`#comingSoon`, `#backToSkate`) and the JavaScript that shows it, or rewrite it as a neutral "This sport's catalog couldn't load. Try again" error state, if the code still needs a fallback. Replace the `<noscript>` text with links to all four sports.
3. **A one-line tagline** on the homepage, above the catalog, small and quiet: *"Every shop's sale rack for skate, ski, bike and BMX, in one place."* One line on phones at 390 px; it must not push the first row of deals down noticeably.
4. **Link previews:** on `index.html` and every sport page, add `<meta name="description">` plus `og:title`, `og:description`, `og:type=website` and `og:url`. Example for the Skate page: description "Skate decks, wheels, trucks, shoes and more on sale at skate shops, updated daily." Write a matching line per sport. No `og:image` yet (the owner can add one later).
5. **Titles:** `page.py` line ~2123 builds `<title>{sport.brand} | {date}</title>`. Make every page read **"ShredDeals · Skate deals"**, "ShredDeals · Ski deals", "ShredDeals · MTB deals", "ShredDeals · BMX deals", and the homepage "ShredDeals · Gear on sale". Drop the date from the title (the page already shows "last scan"). Titles are not part of any URL, `localStorage` key or saved view, so old links are unaffected. Change only the visible title text; leave `sport.brand` wherever else it's used.
6. **Status labels start empty.** `#myStuffStatus` ("Loading catalog tools…") and `#catalogLoading` text start empty or visually hidden, and JavaScript sets them when there's something to say. The loading skeleton itself can stay.

**Not now (owner, 2026-11-28):** rendering the catalog directly on the homepage instead of in the `#skateFrame` iframe. That's what search traffic would need, and the owner will come back to it. Lazy-loading the My stuff drawer isn't worth it either (the homepage is ~6 KB).

**Don't change:** URL parameters, `localStorage` keys, the saved-view format, or anything the existing navigation tests rely on.

**Tests:**
- **Python:** each built page has a `<meta name="description">`, the `og:` tags and the new title; Skate's title no longer contains "SkateDeals".
- **Browser checks** (pattern: `ci/check_category_navigation.cjs`):
  - with JavaScript disabled, the homepage and the MTB page show four working sport links;
  - with JavaScript, tabs look and behave as today at desktop and 390 px;
  - the "Coming soon" text appears nowhere in the HTML.

## 29. Page structure: an `<h1>`, and closed drawers after the content (owner, 2026-11-28)
**Why:** a second outside review (read without JavaScript) still found clutter first. Task 28 fixed the links, the tagline and the titles, which are live. But in `index.html` the **My stuff** drawer's text ("Saved views… View name… Save current view… Cancel rename") comes **before** the sport links and the catalog in the HTML. The drawer is correctly `hidden` with `role="dialog"`, so screen readers skip it; the problem is the source order a bot reads. **No page has an `<h1>`**.

**Wanted:**
1. **One `<h1>` per page.**
   - **Homepage:** the tagline can be the `<h1>` ("Every shop's sale rack for skate, ski, bike and BMX, in one place"), or use a visually-hidden `<h1>ShredDeals</h1>` with the tagline kept as is.
   - **Sport pages:** a visually-hidden `<h1>ShredDeals: Skate deals</h1>` (etc.), or the existing heading promoted.
   - No visible layout change.
2. **Closed drawers after the main content.** Move the **My stuff** panel (`#myStuffPanel`) and the categories panel in the HTML so they come after `<main>`, or keep their markup in a `<template>` that's cloned when first opened. The toggle buttons stay where they are; the drawers open, look, focus-trap and close exactly as today.
3. **Don't change** URL parameters, `localStorage` keys, saved-view format or element ids the scripts and tests use.

**Not now:** deals visible without JavaScript on the homepage (parked with the search-traffic work, task 28 "Not now").

**Tests:**
- **Python:** each built page has exactly one `<h1>`; in `index.html` the sport links come before "Save current view".
- **Browser checks:** My stuff and Categories open and close as before at desktop and 390 px; keyboard focus moves into the drawer and back to its button.

## 30. MTB parts headings open on their main types (owner, 2026-11-29)
**Why:** the owner sorted Tires by "Sale price, low to high", which is what anyone after the cheapest tire does. The whole first screen was tubes and sealant; Wheels, Suspension, Drivetrain and Brakes were the same (0 of the first 16 were wheels, forks or shocks). Task 24's optional default is now approved: **each heading opens on its main items, with All and the parts one tap away.**

**Data (Claude's PR "MTB: headings open on their main types"):**
- The MTB Type facet (`mtb_type`, in `sports/mtb/facets.py`) gains a `main` list next to `order`: `sports/mtb/kinds.MAIN_VALUES`.
- Per heading (`kinds.MAIN`, keyed by store category):

  | Heading | Main (default) | Parts (one tap away) |
  |---|---|---|
  | Tires | Tires | Tubes, Tubeless & Repair |
  | Wheels | Wheels, Hubs, Rims | Hub Parts, Rim Tape & Valves, Spokes |
  | Suspension | Forks, Rear Shocks | Coil Springs, Fork Parts, Shock Parts |
  | Drivetrain | Groupsets, Cranks, Chainrings, Chains, Cassettes, Derailleurs, Shifters, Bottom Brackets, Chain Guides | Drivetrain Parts |
  | Brakes | Brakes, Levers, Rotors | Pads, Brake Parts |
  | Cockpit | Handlebars, Stems, Grips, Saddles, Seatposts, Dropper Posts, Headsets | Cockpit Parts |

- `order` now lists main types first, then parts, so task 24's divider can sit at the first value not in `main`. Use the `main` list, not the "ends in Parts" rule.
- Every MTB listing under these headings now has a Type, including stores with no variant offers (Universal Cycles had none, so its 162 tires were missing from the Type chips' counts).

**Wanted:**
- **Default:** opening an MTB parts heading with no `mtb_type` in the URL shows only its main types. The chip row reads **Main items** (selected, with its count) · All · each type. Picking All shows everything, including parts.
- **Sort and counts follow the selection,** so "low to high" on Tires starts with tires.
- **Links:**
  - A link with `mtb_type=…` opens exactly that, as today.
  - A link with no `mtb_type` opens on Main items.
  - Choosing All must survive a reload and a shared link. Use a value of the existing parameter (`mtb_type=all`), not a new parameter.
  - Saved views keep working. An old saved view with no Type opens on Main items.
- **Where it applies:** only headings whose Type field has a `main` list (MTB Suspension, Wheels, Tires, Drivetrain, Brakes, Cockpit). Search results, the All headings view, and other sports are unchanged.
- **Clear all** returns to Main items, the heading's default.

**Keep:** URL parameters, `localStorage` keys and the saved-view format, apart from the added `all` value. Filters stay fully visible (owner, 2026-11-29).

**Tests:** in the `ci/` pattern, with an MTB Tires fixture (tires, tubes, sealant):
- **Opening and sorting:** opening Tires shows only tires, and its first card sorted low to high is a tire.
- **All:** picking All shows the tubes, the URL holds `mtb_type=all`, and a reload keeps All.
- **Old links:** `mtb_type=Tubes` still opens tubes.
- **Counts:** Main items' count equals the sum of the main types' counts.
- **Phone:** works at 390 px.

## 31. Skate › Apparel: Type, Gender and Size filters (owner, 2026-11-29)
**Why:** Apparel is now a heading on every sport ("expand to all the other sports too"). MTB, Ski and BMX get its filters from the shared technical-offer sidebar with no UI work. Skate's sidebar is built separately in `page.py`/`page.js`, so Skate › Apparel shows its listings but no filters yet. Filters are the site's key differentiator and stay fully visible (owner, 2026-11-29).

**Data (Claude's PR "Apparel on every sport"):**
- Skate apparel listings have `part: "Apparel"` and per-variant `technical_offers[].specs` with:
  - `apparel_type`: Shorts, Liner Shorts, Bibs, Jerseys, Pants, Jackets, Vests, Tees, Hoodies, Shirts, Base Layers, Socks, Hats;
  - `apparel_gender`: Men's, Women's, Youth, Unisex;
  - `apparel_size`: XXS–XXXL, waist sizes 28–42, One size.
- The listing's `technical_specs` holds the same keys, counting only in-stock sizes.
- The field definitions to mirror are `sports/apparel.py` `facet_fields(prefix)`. Other sports use the params `<sport>_appareltype`, `<sport>_gender` and `<sport>_appsize`.
- **Skate uses new params** `skate_appareltype`, `skate_gender`, `skate_appsize`. No existing parameter is renamed.
- The heading is `Apparel`, last in Skate's `PART_ORDER` (after Sneakers).

**Wanted:**
- **Filters:** on Skate › Apparel, the same three filters as the other sports. Type, Gender and Size, in the order of `sports/apparel.py` `TYPES`, `GENDERS` and `SIZES`, each value with its count.
- **Size:** counts only offers that are `available`.
- **Placement:** filters show only on the Apparel heading.

**Keep:** URL parameters, `localStorage` keys and the saved-view format.

**Tests** (in the `ci/` pattern, with a fixture of a few skate tees, hoodies and pants):
- **Counts:** each filter's counts.
- **Picking:** choosing Hoodies shows only hoodies, and the URL holds `skate_appareltype=Hoodies`.
- **Size:** a sold-out size isn't counted.
- **Phone:** works at 390 px.

## 32. Five sport tabs: Snowboard (owner, 2026-11-29)
**Why:** Snowboard is the fifth sport ("add snowboarding gear ... start with Tactics"). Its scrape, data and page are live from Claude's PR #401 at `snowboard/sale_items_chart.html`. The page uses the shared sidebar; its filters are in `sports/snowboard/facets.py`. Its **tab and sport links are off** (`listed=False` on `sports.SNOWBOARD`) because the browser checks in `ci/` assume four sports. Turning them on is this task.

**Wanted:**
1. **Add the tab:** in `previews/sports.json`, after Ski (`{"id": "snowboard", "label": "Snowboard", "catalog": null, "categories": [], "facets": {}}`). Set `listed=True` on `SNOWBOARD` in `sports/__init__.py` (or remove the flag). `sports.SPORTS` is already in tab order: Skate, Ski, Snowboard, MTB, BMX.
2. **Update the browser checks that pin four sports:**
   - `ci/check_category_navigation.cjs`: `sportPaths`, the link count 4, the per-sport loops and targets (Snowboard's first heading is Snowboards).
   - The same in any other `ci/*.cjs` that loops over skate/ski/mtb/bmx.
   - The Python tests that list four sports: `test_shreddeals.py`, `test_shreddeals_publish.py`, `test_sport_site.py`, `test_unified_header.py`. Claude's first version of #401 had them passing with five sports; see that PR's history.
3. **Phone fit:**
   - Check that five tabs fit at 320–390 px. If not, scroll them sideways rather than wrap them or shrink the text below a readable size. Desktop unchanged.
   - "Snowboard" is the longest label; check it doesn't push the header buttons off screen.
4. **Tagline:** may now name snowboard ("skate, ski, snowboard, bike and BMX", `sports/site.py` `TAGLINE`).

**Keep:** URL parameters, `localStorage` keys, the saved-view format. `?sport=snowboard` must open the Snowboard tab.

**Tests:**
- **Screenshots:** the header at 320, 390 and desktop, with five tabs.
- **Tabs:** each tab opens its sport.
- **Checks:** all browser checks green.

## 33. "Didn't work?" on promo codes (owner, 2026-12-02)
**Why:** the owner tried two NHS codes on the strip and both were refused at checkout ("we dont want to keep sending bad codes and having me manually test them"). Visitors can now tell us. Claude's PR adds the Worker endpoint and makes the promo check stop listing a reported code at its next run.

**API** (on the alerts Worker, the same base as email alerts: `ALERTS_UI_CONFIG["apiBase"]` in `page.py`):
- `POST {apiBase}/v1/promo-report`, JSON `{"store": "<store>", "code": "<code>"}`. Take both from the offer's `data-promo-id` (a JSON `[store, code]`), exactly as written.
- Replies:
  - `202 {"ok": true}`: thanks.
  - `400`: bad code.
  - `403`: wrong origin; only `https://shreddeals.com` is allowed.
  - `429`: 20 reports a day per visitor.
  - `503`: reports are off.
- No cookies and no personal data. The Worker keeps an HMAC of the IP, never the IP.

**Wanted:**
- **Button:** a small "Didn't work?" text button on each offer that has a code. Not on "No code" offers. Put it in the ⓘ details popover, or next to the code if it fits on a phone.
- **After a tap:**
  - Show "Thanks, we'll stop showing it" in `#promoStatus`, the existing live region.
  - Hide that offer for this visitor, the same way × hides it: add it to the existing dismissed set and key, so nothing new needs storing.
  - On a network error or a non-202 reply, still hide it. Say "Thanks" without promising anything.
- **One tap per code per visitor:** the hide already covers that.
- **When `apiBase` is empty:** hide the button entirely.

**Keep:** URL parameters, `localStorage` keys (reuse the promo dismiss key; no new key) and the saved-view format. The strip's layout and the × button stay as they are.

**Tests** (in the `ci/` pattern):
- **Report:** a mocked `fetch` gets one POST with the offer's store and code. The offer hides, and the status text shows.
- **No code:** "No code" offers have no button.
- **Off:** with an empty `apiBase` there's no button.
- **Phone:** works at 390 px; the strip doesn't grow taller than today.

## 34. "Top deals" tab after BMX (owner, 2026-12-05)
**Why:** the owner browses the top picture rows of one category at a time, and nothing shows the best deals across all sports. They looked at two mockups (a strip above the tabs, and a tab before Skate) and chose a **tab after BMX**: "up top ... would become the main view and bump the current main view down. and before skate takes prominence too". Rule 10 in `docs/menu-wireframe.md`.

**Data (Claude's PR, done):**
- `navigation/top-deals.json` is written by `python -m previews.publish`, which every scrape and page rebuild already runs.
- The homepage config holds `topDealsURL`, a versioned URL like the categories files.
- Shape: `{"shown": 60, "per_heading": 3, "per_sport": 24, "deals": [...]}`.
- Deals are already ranked best first, at most 3 per heading and 24 per sport, with one colour per product.
- Each deal: `sport` (skate/ski/snowboard/mtb/bmx), `heading` (the menu heading, e.g. "Boots", "Apparel"), `name`, `brand`, `store`, `url` (the store's page), `image`, `price`, `was`, `percent`, `all_time_low` (bool), `price_drop` (bool), `rank`.

**Wanted:**
1. **Tab:** "Top deals" in the sport tab row, after BMX (`previews/sports.json`), e.g. `{"id": "top", "label": "Top deals", ...}`. It needs no catalog page: it renders from the feed. The 🔥 icon is optional.
2. **Page:**
   - **Heading and line:** "Top deals across all sports" and one short line ("The best deals right now from every sport: biggest markdowns, all-time lows and fresh price drops.").
   - **Grid:** the same card style as the sport pages: image, a sport·heading tag (e.g. "Ski · Boots", one colour per sport), store, name, ↓ percent, "Was $X · Now $Y". "All-time low" and "Just dropped" badges come from the booleans.
   - **Order:** the feed's order. Show the first `shown` (60) of the deals that pass the filters.
3. **Filters:**
   - **Chips:** All / Hot (`all_time_low` or `price_drop`) / All-time lows / Just dropped.
   - **Sport tick-boxes:** all on by default.
   - **Count:** how many are shown.
   - **Visible:** filters stay visible, never tucked away (owner, 2026-11-29).
4. **Clicks:** a card opens the store's page in a new tab, like the sport pages' cards. Optionally, a small link under the grid to each sport's page.
5. **Phone:**
   - The six tabs fit at 320–390 px by scrolling sideways, as task 32 did for five. "Top deals" must not push the header buttons off screen.
   - Two cards per row on a phone.

**Keep:** URL parameters, `localStorage` keys and the saved-view format. `?sport=top` opens the tab. Old `?sport=` links still open their sport, and Skate stays the default tab.

**Tests** (in the `ci/` pattern, with a small fixture feed):
- **Order:** cards render in feed order, capped at 60.
- **Filters:** each chip and sport tick-box filters correctly, and the count updates.
- **Tab:** `?sport=top` opens the tab, and the tab row has six tabs with Top deals last.
- **Phone:** works at 390 px, with no sideways page scroll.
- **Browser checks:** update any that pin five tabs (see task 32).

## 35. Search finds deals in the other sports (owner, 2026-12-05)
**Why:** the owner searched "Bluebird" on BMX and got nothing. The Odyssey Bluebird chain was on MTB (Claude's #424 now lists BMX-brand parts from bike shops on BMX too). Owner: "the search should be super robust ... typing something will give results if it exists on the site". Search only looks in the open sport.

**Data (Claude's PR):**
- For each sport, `python -m previews.publish` writes `navigation/search-<sport>.json`: `{"aliases": <that sport's search words, as its page configures them>, "rows": [...]}`.
- Each row has the same keys as a deal row's `dataset` that `SkateSearch.docFromRow` reads: `id name brand part store shape duros size diameters widths specs`. It also has `price original discount` and `truckNatives` (e.g. "independent:159 independent:149").
- The homepage config's `searchIndexes` maps sport id → versioned URL.
- Total ~3.3 MB, ~460 KB gzipped. Fetch a sport's file only the first time a search needs it, and cache it for the visit.

**Wanted:**
1. **When:** a search is typed on any sport page (debounced like the page's own search). Count the matches in **each other** sport, and in the open sport when it's run from the Top deals tab.
2. **Show it:**
   - A line under the result count, e.g. **"Also found: 1 in MTB · 3 in BMX"**. Each part links to that sport with the same search (`?sport=<id>&q=<query>`, the existing search parameter; don't rename it).
   - When the open sport has **no** results, make it prominent: "No matches in BMX. Found 1 in MTB →".
   - Nothing when the other sports have no matches.
3. **Count exactly as that sport's page would.** This was verified in Node against the real files (the owner's list: "bluebird", "blubird", "tld shorts", "indy 159", "53mm wheels", "goggles under $50", "29 tires", "knee pads"):
   ```js
   // Per other sport s: f = await fetch(searchIndexes[s]).json()
   SkateSearch.configure(f.aliases);              // that sport's words ("tld" = Troy Lee on MTB)
   const index = SkateSearch.createIndex(f.rows.map(SkateSearch.docFromRow));  // build once, keep
   const p = SkateSearch.parseQuery(query), t = p.filters;
   const hits = p.remainingText ? SkateSearch.search(index, p.remainingText) : null;
   const prefer = p.preferText ? SkateSearch.preferred(index, p.preferText) : null;
   const ok = f.rows.filter(r =>
     (!hits || hits.has(r.id)) &&
     (!t.parts || t.parts.includes(r.part)) &&
     (!t.stores || t.stores.includes(r.store)) &&
     (!t.truckNatives || t.truckNatives.some(k => (" " + (r.truckNatives || "") + " ").includes(" " + k + " "))) &&
     (t.priceMin == null || +r.price >= t.priceMin) && (t.priceMax == null || +r.price <= t.priceMax) &&
     (t.discountMin == null || +r.discount >= t.discountMin) &&
     SkateSearch.rowAllows({diameter: t.diameter, width: t.width, duros: t.duros}, r));
   // A narrower word than its category ("goggles", "knee pads"): count only those when there are any.
   const narrow = prefer && prefer.size ? ok.filter(r => prefer.has(r.id)) : [];
   const count = (narrow.length ? narrow : ok).length;
   SkateSearch.configure(OWN_ALIASES);            // put the open page's words back
   ```
   `SkateSearch` keeps one vocabulary, so configure the other sport's words, then build or search, then restore the page's own. Build each index once (normalized with its own words) and reuse it.
4. **Phone:** the line wraps nicely at 390 px and adds at most one line of height.

**Keep:** URL parameters (`q`, `sport`), `localStorage` keys and the saved-view format. The page's own results and counts are unchanged.

**Tests** (in the `ci/` pattern, with a two-sport fixture index):
- **Other sports:** "bluebird" on BMX shows "1 in MTB" with the right link.
- **Typo:** "blubird" still matches.
- **Filters:** a typed filter is applied ("indy 159" counts only Skate's 159 trucks), and "goggles" counts goggles, not all protection.
- **Nothing found elsewhere:** no line.
- **Loading:** an index loads only once.

## 36. Tell the Worker when a search finds nothing (owner, 2026-12-05)
**Why:** the owner approved anonymous zero-result search logging, to learn what visitors look for that the site doesn't have. Claude's PR adds the Worker endpoint and a weekly report (`docs/search-misses.md`, from `search_misses.py`), which the store monitor turns into synonyms and store candidates.

**API** (the alerts Worker, `ALERTS_UI_CONFIG["apiBase"]` in `page.py`, as in task 33):
- `POST {apiBase}/v1/search-miss`, JSON `{"sport": "<skate|ski|snowboard|mtb|bmx|top>", "query": "<what was typed>"}`.
- Reply `202` (including when the Worker chooses not to keep it); `400` for an unknown sport, `403` for a wrong origin, `429` when rate limited, `503` when off. Ignore the reply; never show an error.
- The Worker normalizes the query and keeps a daily-salted visitor hash, never the IP. It drops queries that look like emails, links or phone numbers.

**Wanted:**
1. **When:** a typed search finds **no deal in the open sport and none in any other sport**. Use task 35's counts. Before task 35 lands, use the open sport alone.
2. **Only settled searches:** send after the visitor stops typing for about 1.5 s or presses Enter, not on every keystroke.
3. **No repeats:** at most once per query per page visit, and not for queries under 2 characters.
4. **Typed filters count:** the query is what was typed, filters included ("goggles under $10"). If filters chosen in the sidebar (not typed) are what empty the results, don't send.
5. **Off switch:** nothing is sent when `apiBase` is empty. Use `fetch` with `keepalive: true` and no cookies (`credentials: "omit"`).

**Keep:** URL parameters, `localStorage` keys and the saved-view format. Nothing visible changes.

**Tests** (in the `ci/` pattern):
- **Sent once:** a zero-result query posts once with the sport and query.
- **Not sent:**
  - a query with results, or with results in another sport;
  - a second identical query, or one under 2 characters;
  - when the sidebar's filters are what empty the results;
  - when `apiBase` is empty.

## 37. Typed sizes and specs on every sport (owner, 2026-12-05)
**Why:** the owner wants search to "give results if it exists on the site". Spec words already match ("boa", "mips", "hardtail", "gripwalk"), but numbers and sizes didn't. Skate's typed sizes ("53mm", "8.25", "indy 159") work; on the other sports these found nothing or the wrong things: "180cm skis", "100mm waist", "mondo 26.5", "120 flex", "158cm snowboard", "size 10 snowboard boots", "medium helmet", "large knee pads", "carbon frame large".

**Data (Claude's PR, done):**
- Each `navigation/search-<sport>.json` now has `fields`: every filter with `key`, `param` (the URL parameter), `label`, `words` (what people type for it: "ski length", "length", "cm"; "mondo", "boot size", "size"…) and `categories` (the headings it applies to).
- Each field has `values`: `{value, min?, max?, unit?, words?}`. The numbers are parsed from the value ("150–159 cm" → 150–159 cm; "Stiff (105–120)" → 105–120; "Under 85 mm"; "25T"; `20"` → 20 in), and sizes carry names (M → "medium", "med", "md"; XL → "extra large").
- Each row has `values`: `"ski_length=180–189 cm|ski_gender=Men"`, its filter values by URL parameter.
- Fix: deal rows now get their spec words. The index builder had been missing them, so "158 snowboard" found nothing.

**Reference:** `docs/typed-specs-reference.cjs` runs in Node against the published files and turns each failing query above into the right filter. For example, "177 skis" → ski length 170–179; "29 x 2.4 tire" → wheel 29 + tire width 2.4; "medium bindings" → snowboard binding size M; "12 speed cassette" → 12-speed. The rules it follows:
1. **Candidate fields:** only fields that apply to the typed category, or to any category if none was typed.
2. **Size words** (`values[].words`): match whole words. A one-letter size ("m", "l") only counts next to a field word ("size m").
3. **Numbers:** a number, with an optional unit typed or glued ("180cm", `20"`, "25t", "12 speed"), picks every value whose range holds it.
   - Prefer a field whose word is typed ("120 flex", "mondo 26.5", "150mm travel").
   - Then prefer a closed range over an open-ended one ("177" is a ski length, not the "over 20 m" turn radius).
   - If it's still ambiguous, leave it as words.
4. **What the visitor sees:** the picks become the **same filter as ticking those boxes** (the field's `param` and values), shown as a removable chip like Skate's "53mm". The matched words are removed from the free-text part of the query.

**Wanted:**
- **Engine** (`search/search.js`): `parseQuery` reads typed specs from a sport's `fields`, returning `filters.specs = {param: [values]}` plus chip tokens. Skate's existing size, durometer and truck parsing is unchanged.
- **Page:** apply `filters.specs` like the sidebar's own technical selection (same values, same `SportSpecFilters.allows` path) without changing the sidebar, as typed store and category filters already work. The page can take its own sport's `fields` from its `navigation/search-<sport>.json` (it's fetched for task 35 anyway) or have `page.py` embed them.
- **Task 35** ("Also found in…"): another sport's counts apply its picks to `rows[].values`, as the reference does.

**Keep:** URL parameters, `localStorage` keys and the saved-view format. Skate's search behaviour and results are unchanged.

**Tests** (in the `ci/` pattern, from a small fixture): each example above becomes its filter and chip; removing the chip widens the results; an ambiguous number stays as words; a bare "m" doesn't pick a size.

## 38. Instant preview while typing (owner, 2026-12-05)
**Why:** the owner wants search to feel premium on a phone. The best matches should appear, with photo and price, as you type, from every sport, before pressing Enter. The owner chose **option A**: photos in a separate file fetched only when a preview shows, so the first search stays light.

**Data (Claude's PR, done):**
- `navigation/cards-<sport>.json`: `{"<row id>": ["<store page url>", "<photo url>"]}`, the same ids as `navigation/search-<sport>.json` rows (task 35). Photo may be `""`.
- The homepage config's `searchCards` maps sport → versioned URL.
- Search rows now also carry `score`, the deal score (0–100).
- Sizes, gzipped: Skate ~85 KB, Ski ~186 KB, Snowboard ~102 KB, MTB ~317 KB, BMX ~45 KB. Fetch a sport's cards only when one of its deals is about to show in the preview, and cache them for the visit.

**Wanted:**
1. **Dropdown:** under the search box, after ~250 ms without typing and once the query has 2+ characters, show the **top 5 matches across all sports**. Each one shows: photo, name (2 lines max), store, "↓ N%", price, and a small sport tag when it's from another sport. The current sport's results come from its own index; others from task 35's indexes.
2. **Ranking:**
   - Order by search relevance (`SkateSearch.search` hit score, plus `preferred` first, as the page's Best match does).
   - Among close matches, put the better deal first: blend in `score` (e.g. relevance × (1 + score/200)).
   - Apply the query's typed filters (task 37) the same way as the counts.
3. **Tapping:** a card opens the store page in a new tab (`rel="noopener"`), like the sport pages' cards. Enter, or "See all N results", runs the normal search. Arrow keys and Escape work; tapping outside closes it.
4. **Empty:** no matches anywhere → no dropdown; the zero-result path (task 36) handles it.
5. **Phone:** the dropdown fits 390 px, doesn't cover the search box, and the page doesn't jump. Photos lazy-load, with the existing placeholder on error.

**Keep:** URL parameters, `localStorage` keys and the saved-view format. The existing suggestions dropdown (`aria-label="Search suggestions"`) can be merged into this one rather than stacked. Filters stay fully visible (owner, 2026-11-29).

**Tests** (in the `ci/` pattern, with fixture index and card files):
- **Top 5:** order across two sports, with the better deal first among equal matches.
- **Loading:** a sport's cards load once, and only when needed.
- **Keys and taps:** arrow keys and Enter work; tapping opens the store link.
- **Empty and phone:** no dropdown when there are no matches; it fits at 390 px.
