# Store decisions

An append-only log of decisions about how the store is set up: catalogue,
collections, menus, shipping and content. Most of these live in the Shopify
admin, not in the theme code, so this is the only place the reasoning is
written down. For the current state and open items, see
[store-status.md](store-status.md).

Add new entries at the bottom. Don't edit old ones. If a decision changes, add
a new entry that says which one it replaces, and mark the old one
**Superseded by #N**.

Each entry records what was decided, why, what was rejected, and how to apply
it day to day.

---

### 1. Gifting uses one `gift` tag plus price-tier collections

24 October 2026

**Decision:** A product counts as a gift when it has the plain tag `gift`.
Four smart collections build the Gifting menu: `gifting` (tag `gift`), and
`gifts-under-1000`, `gifts-under-3000` and `gifts-under-5000`, which add a
price range. The tiers don't overlap: Under ₹3,000 means ₹1,001–3,000.

**Why:** The tag lets the client choose what is gift-worthy, and the price
rule sorts each product into its tier. When a product is repriced it moves
tier on its own, with no re-tagging. Non-overlapping tiers stop the same cheap
items filling all three pages.

**Rejected:**
- *Filter links* such as `?filter.v.price.lte=1000`: they are fragile, have no
  page title or description, and home page sections can't feature them.
- *Price-only collections:* they would pull in everything, including items
  that aren't giftable.

**How to apply:** Tag a new gift product `gift`; its tier follows from its
price. The tag is plain on purpose, to keep it apart from the customer-facing
`#hashtags`.

### 2. The gift set is objects, dupattas and sarees up to ₹5,000

24 October 2026

**Superseded by #39:** the product-processing workflow no longer marks any
product as a gift. Gifting is deferred to a future separate automation.

**Decision:** Every active product up to ₹5,000 of these types was tagged
`gift`: Miniature, European jewellery, Ceramics, Wooden Antique Box, Dupatta
and Saree. That was 282 products. Unstitched salwar suits are left out.

**Why:** Small objects are almost all under ₹1,000. Without textiles, the
₹5,000 tier would have been empty.

**Rejected:**
- *Objects and dupattas only:* only 6 products in the ₹5,000 tier.
- *Everything up to ₹5,000:* the least curated option.

**How to apply:** Tagging isn't automatic. New products of these types need
the `gift` tag added by hand.

### 3. Keep collections even when they leave the menu

24 October 2026

**Decision:** The menu can be simplified without deleting collections. A
collection can stay published and be used on the home page without appearing
in any menu.

**Why:** In October 2026, deleting the miniature, salwar and jewellery
collections broke the home page. Links returned 404s, Dawn's placeholder
products appeared, and collection tiles went blank.

**How to apply:** Before deleting or renaming a collection's handle, search
`templates/` and `sections/*.json` for the handle. To take something off the
menu, edit the menu, not the collection.

### 4. Miniature material collections are smart and reuse the old handles

24 October 2026

**Decision:** Glass, wooden and porcelain miniatures are smart collections:
product type Miniature plus a material tag. They reuse the deleted collections'
handles (`miniatures-hand-blown-glass-decor-items`, `miniatures-wooden`,
`miniatures-porcelain`).

**Why:** Reusing the handles made the home page tiles and editorial slider work
again with no theme change.

**How to apply:** Give a new miniature the type Miniature and its material tag,
and it appears in the right collection. There is no bone china tag yet, so the
Bone China tile is disabled in `templates/index.json`. Re-enable it once there
is stock.

### 5. Sarees and Miniatures stay manual collections

24 October 2026

**Decision:** Periwinkle Sarees and Periwinkle Miniatures stay manual. On
24 October, all active sarees and miniatures were added to them by hand.

**Why:** Shopify can't convert a manual collection to a smart one; it would
have to be deleted and recreated. Periwinkle Sarees also uses a hand-arranged
sort order that a smart collection would lose.

**Rejected:** Recreating both as smart collections based on product type. It
was considered, and deferred.

**How to apply:** Add each new saree or miniature to its collection by hand.

### 6. Accessories is hidden from menus until Bags has stock

24 October 2026

**Decision:** Accessories → Bags was removed from the main menu and the footer.
The collection stays, holding one product (Festival Canvas Tote).

**Why:** An empty or near-empty page in the main menu looks unfinished at
launch.

**How to apply:** Add the menu item back once there are enough bags to fill a
page.

### 7. Heirloom links to a collection built from the `#heirloom` tag

24 October 2026

**Decision:** The Heirloom menu item, previously `#`, links to a new smart
collection, `heirloom` (tag `#heirloom`).

**Why:** 22 products already carried the tag, and a dead menu link isn't
acceptable at launch.

### 8. No dead links in menus

24 October 2026

**Decision:** Every menu item points to a real page. Footer Help links go to
the policy pages. FAQs was removed because there is no FAQ page.

**How to apply:** If an FAQ page is created, add FAQs back to Footer — Help.

### 9. Duplicated listings are renamed or drafted, never deleted

24 October 2026

**Decision:** Many products were listed by duplicating an existing product, so
they carried "(Copy)" or identical titles.
- Listings that are a different piece, with their own photos, were renamed
  after what the photo shows (31 products).
- Listings with no image, or identical to another listing, were set to draft
  (9 products).
- Nothing was deleted.

**Why:** Most pieces are one of a kind, with one unit each. Identical titles
confuse shoppers and search engines, but the listings are real stock.
Drafting can be undone; deleting can't.

**How to apply:** When duplicating a product to list a new piece, change the
title, photos and description before activating it.

### 10. Product handles follow titles, with redirects

24 October 2026

**Decision:** 338 product handles were rebuilt from the product title,
replacing `-copy`, `untitled-…` and handles named after a different product.
Long handles are cut at a word boundary to about 80 characters. Shopify
redirects (301) the old URLs.

**Why:** Clean URLs read better when shared and rank better. The redirects
keep any old links working.

**How to apply:** When duplicating a product, fix its handle too (Search engine
listing → URL handle).

### 11. No marketplace brand names in titles

24 October 2026

**Decision:** Supplier brand names were removed from product titles and
descriptions: Kalini, Krutikraft, WOODHANG, KPNG and AWOEZ.

**Why:** They make listings look resold from a marketplace. That clashes with
the curated, handmade positioning.

### 12. Shipping is weight-based, with free shipping from ₹10,000

24 October 2026

**Decision:** Domestic shipping stays weight-based (₹249–₹499). An automatic
discount makes shipping free on orders of ₹10,000 and above. It combines with
product and order discounts.

**Why:** The shipping policy and the announcement bar already promised free
shipping at ₹10,000, but nothing applied it.

**How to apply:** If the threshold changes, update the discount, the shipping
policy and the announcement bar text together.

### 13. Product weights are deliberately 0 for now

24 October 2026

Superseded for five categories by the supplied averages on 29 November; see
decision 41. Home Decor is still pending.

**Decision:** Weights stay at 0 kg until average weights for sarees, dupattas
and miniatures are provided. They will then be set in bulk by product type.

**Why:** There's no per-item weight data yet. An average per type is accurate
enough for the shipping bands.

**Known effect:** Until then, every order pays ₹249 and Shiprocket can't book
couriers.

### 14. One set of contact details everywhere

24 October 2026

**Decision:** Customer-facing contact details are
`support@periwinklebysherry.com`, +91 99726 95620, and the Bengaluru returns
address, written as in [store-status.md](store-status.md#contact-details).

**Why:** The site mixed a Gmail address, two phone numbers, and both
"Bangalore" and "Bengaluru".

**How to apply:**
- In the theme, set the email explicitly, because some sections fall back to
  the store email (Gmail) when left blank.
- The store's own email and phone are in Settings → General.

### 15. Theme changes go through PRs; store data changes are logged here

24 October 2026

**Decision:**
- Theme code and template JSON change only through pull requests from a fresh
  branch off `main`.
- Store data (products, collections, menus, discounts) is changed directly in
  Shopify. Anything structural is recorded in this file.

**Why:** `main` syncs to the live theme both ways, so PRs are the review step
for theme changes. Store data has no version history. Without this log, the
reasoning behind it is lost.

### 16. Every variant tracks stock and stops selling at zero

24 October 2026

**Decision:** Every variant has **Track quantity** on and **Continue selling
when out of stock** off. On 24 October, 181 variants were changed:
- 161 were tracked but kept selling past zero;
- 17 weren't tracked at all;
- 3 were drafts set to keep selling.

**Why:** Most pieces are one of a kind. A storefront that keeps selling past
zero takes orders for pieces that are already gone.

**Known effect:** 36 products with 0 or less in stock now show "Sold out".
They include 32 of the 44 jewellery pieces, whose stock was probably never
entered. Their quantities need entering; see
[store-status.md](store-status.md#should-fix-soon).

**How to apply:** New products must keep both settings. Shopify tracks
quantity by default, but check that **Continue selling when out of stock** is
off before activating a product.

### 17. Product descriptions state only what is known

24 October 2026

**Decision:** On 24 October, drafting notes ("(confirm: …)", "[add details]",
"[please confirm …]") were removed from 31 descriptions:
- Fabric comes from the product title or variant name, which are already
  public.
- Unconfirmed details (blouse piece, length, dye type, exact weave) were
  removed, not guessed.
- Four descriptions that had lost their opening paragraph were given a short
  opening based on their title, photo and existing text.

**Why:** A wrong fabric or length on a product page is a returns and trust
problem. A missing line is not.

**How to apply:** When the client confirms a detail (blouse piece included,
5.5 m length, natural dye), add it back to that product's Details list.

### 18. Ship within India only

25 October 2026

**Decision:** The "International" shipping zone was deleted from the General
shipping profile. Only the Domestic (India) zone remains, with its six weight
bands.

**Why:**
- The shipping policy says the store ships within India only.
- The store only sells to India, so the zone was dormant.
- If international selling were ever turned on, the zone would have started
  charging a flat ₹1,800 that nobody had chosen on purpose.

**What was removed:** a flat ₹1,800 "International" rate to 28 countries.
- Europe: AT, BE, CH, CZ, DE, DK, ES, FI, FR, GB, IE, IT, NL, NO, PL, PT, SE
- Rest of world: AE, AU, CA, HK, IL, JP, KR, MY, NZ, SG, US

**How to apply:** To start shipping abroad:
1. Add the countries to a market (Settings → Markets).
2. Create a zone with rates in Settings → Shipping and delivery.
3. Update the shipping policy in the same change.

### 19. Shopify's SKU field is the product register, fed by an intake form

1 November 2026

**Superseded by #22**, which replaces the intake form and makes the shortcuts' register
the record of new products. The SKU format still applies.

**Decision:**
- The unique ID for each piece lives in its Shopify **SKU** field. No
  separate notebook or hand-kept sheet duplicates it.
- New products come in through a Google Form (one per piece) that feeds a
  Google Sheet. The sheet assigns the next SKU per category, and Sagar lists
  products from it. See adding-products.md (since removed).
- Target SKU format: `PBS-<CODE>-<NNN>`, with one code per category. This is
  confirmed once the client answers the questions in
  [sku-audit.md](sku-audit.md).

**Why:**
- The SKU already prints on packing slips and Shiprocket labels, drives admin
  search and groups inventory reports.
- A hand-kept list of IDs and links goes stale as products are renamed,
  duplicated or moved, and 338 URLs changed in October alone.
- The form also captures facts the photos can't show (fabric, length, blouse
  piece, quantity, weight), whose absence caused much of the October
  clean-up.

**Rejected:**
- *A Google Sheet of ID and product link, maintained by hand:* it's a second
  copy that drifts.
- *Carrying on with the notebook:* that's how 48 SKUs ended up shared by
  different pieces.

**How to apply:** Only the intake sheet hands out numbers. If a list is
needed, generate it from Shopify (an export or a sync app) rather than
typing it.

### 20. Heirloom is curated by tag, starting empty

1 November 2026. This supersedes the "22 products already carried the tag"
reasoning in decision 7.

**Decision:** The `#heirloom` tag was removed from all 38 products that
carried it, so the Heirloom collection starts empty. The collection keeps
its rule (tag `#heirloom`), its URL and its menu link. Pieces join it again
only when the tag is added on purpose.

**Why:** Sagar asked for the collection to be emptied without deleting or
otherwise changing the products. The tag had built up on 38 products,
including suit sets. In a smart collection, removing the tag is the only way
to take products out. Nothing else on the products was changed.

**Rejected:**
- *Replacing it with a hand-picked (manual) collection:* this would need a
  new collection and a repointed menu item.
- *Switching the rule to a new tag:* this would leave 38 stale `#heirloom`
  tags behind.

**How to apply:**
- Add `#heirloom` only to pieces that belong in Heirloom.
- Until it has stock, consider taking Heirloom out of the main menu, because
  the link currently leads to an empty page.

### 21. Dupattas are rebuilt from scratch, through the shared album

1 November 2026. This replaces the intake-form part of decision 19. The SKU
field is still the register.

**Partly superseded by #22.** The dupatta rebuild and the 4:5 photos still stand. The
album-comment workflow and `wf-` tags don't.

**Decision:**
- All 60 existing dupatta products were set to **Draft** and their SKUs
  cleared. Dupattas are being rebuilt from scratch, with SKUs restarting at
  `PBS-DUP-001`, as approved by the client.
- New products come in through the client's **shared Apple Photos album**,
  one per category, where the conversation about each piece happens. Products
  are created as drafts in the Shopify app straight from the album photos.
- Each product's status is a `wf-` tag in Shopify:
  - `wf-needs-details`
  - `wf-needs-sku`
  - `wf-needs-photos`
- Refined 4:5 photos (made in Gemini) replace the raw album photo before a
  product goes live.

**Why:**
- The store has never been live, so recreating loses nothing. The old
  dupattas had unoptimised photos and messy, partly shared SKUs anyway.
- The client already uses the album daily, so it adds no new tool for her.
- Adding photos to Shopify from the phone keeps images off Sagar's laptop,
  which is low on disk space.
- Albums can't filter or label photos, so status lives in Shopify, where admin
  views can filter by tag.

**Rejected:**
- *Google Form and sheet (decision 19):* another tool for the client to learn.
- *AirDropping photos to the laptop:* not enough disk space.
- *Deleting the old dupattas outright:* drafting keeps their record until
  the rebuild is done.

**How to apply:** Follow adding-products.md (since removed; see #22). The old
SKUs are kept in
[archive/dupattas-before-rebuild-2026-11.csv](archive/dupattas-before-rebuild-2026-11.csv),
not in Shopify. Delete the old drafts once every dupatta is rebuilt.

### 22. New products and stock changes run through Apple Shortcuts

**Partly superseded by #24**, which brings back `/add-products` without tags. The rest stands.

4 November 2026. This replaces the album-comment workflow and `wf-` tags in decision 21,
and the intake form in decision 19.

**Decision:**
- The client submits products and stock changes on iPhone with Apple Shortcuts. The
  operator processes them with Shortcuts too. See
  [product-operations/](product-operations/README.md).
- Records live as small files in a shared iCloud Drive folder, one per event, with nothing
  deleted.
- Numbers shows tables rebuilt from those records on demand. It isn't where they live.
- Publication status and stock status are separate. A product can be `LIVE` and
  `OUT_OF_STOCK`.
- Shopify is still updated by hand. The shortcuts never change it.
- The shortcuts are generated by scripts in `product-ops/build/`, so they can be recreated.

**Why:**
- Both people can do everything on an iPhone, with no server or paid service.
- Duplicate SKUs are stopped at submission, and every change is logged.
- Numbers actions in Shortcuts reportedly only add rows, so a Numbers register couldn't
  check duplicates or change a status.
- One new file per event can't overwrite another during iCloud sync.

**Rejected:**
- *Numbers as the live register:* it can't be read or updated from Shortcuts, and hand edits
  wouldn't be logged.
- *A permanent shared Numbers workbook fed by Add Row:* offered on 3 November. Sagar chose
  rebuilt sheets instead.
- *`wf-` tags and `/add-products` alongside the shortcuts:* two records of the same status
  would drift. The skill, `docs/adding-products.md` and the form script were deleted. The
  listing checklist moved to
  [listing-checklist.md](product-operations/listing-checklist.md). Git history keeps the rest.

**Known effects:**
- Numbers tables are snapshots. Anything typed into them is lost at the next refresh.
- Photos search can't find SKUs in Shared Album captions, so the operator finds photos by
  submitted date.
- The register only knows products submitted through it, not older Shopify products.

**How to apply:** Change shortcuts through the scripts, not in the app. See
[building-and-signing.md](product-operations/building-and-signing.md).

### 23. The shortcuts assign SKU numbers, replacing the notebook

4 November 2026.

**Decision:**
- In New Product, the client picks a category from a menu, and the shortcut suggests the
  next number, which can be changed. It builds `PBS-<CODE>-<NNN>`.
- The next number comes from the highest in `products/` or the category's starting number
  in `sku-start.json`, plus 1.
- Update Stock and Fix Product use the same menu, with the client entering the number.
- The client's notebook is no longer used for numbers.

**Why:** Most of the problems in [sku-audit.md](sku-audit.md) came from typing SKUs by
hand: mixed formats, the letter O for zero, and misspelt codes. The menu makes those
impossible, and the suggestion removes the need to keep a separate count.

**Rejected:**
- *A counter file:* it could drift from the records, and it would be one more file for two
  phones to overwrite.
- *Four digits, like `0001`:* three digits already grow to `1000` without breaking, and
  this matches the agreed format.
- *`SAR-003` without `PBS`:* decision 19's format stands, and the shortcut adds it.

**Known effect:** the register can't see SKUs on older Shopify products. Set a category's
starting number before using it if it has older products.

**How to apply:** Only change a suggested number for a reason, because numbers skipped this
way aren't suggested again.

### 24. `/add-products` lists what the register holds, and never tracks status

4 November 2026. This reverses the part of decision 22 that deleted the skill.

**Decision:**
- `/add-products` is back, rewritten for the shortcuts. It creates the Shopify draft and takes
  it live. The operator still moves the status with the shortcuts.
- The register owns the SKU, prices, and publication and stock status. Shopify owns the listing
  content, photos and quantity.
- The skill reads the register from the iCloud folder on the Mac, and never writes to it. It
  doesn't use `wf-` or `album-` tags.
- It sets Shopify's cost per item from the register's cost price, as existing products have.

**Why:** Decision 22 removed the skill because two records of the same status would drift. That
came from the tags, not from having a skill. Without it, every listing step is done by hand or
by prompting from scratch, including the SKU clash check.

**Rejected:**
- *Having the skill update the register:* those changes would skip the activity log, and the
  shortcuts are the only writers the design allows for.
- *Having the skill change stock:* stock changes stay with Process Stock Requests for now.

**How to apply:** Run the shortcut first, then the skill. See
[product-operations/README.md](product-operations/README.md#daily-routine).

### 25. The client prints the SKU label right after submitting

4 November 2026.

**Decision:** After New Product, while the piece is still in hand, the client prints a label with its
SKU and sticks it on the piece. The album's photo and caption show which SKU belongs to which piece.

**Why:** New Product creates the SKU at submission, so the label no longer has to wait for the operator's
comment. Labelling straight away makes a wrong label less likely, leaves no piece waiting unlabelled,
and shows at a glance that a piece has been added.

**Rejected:** *Printing once the product is live:* it means checking back on each piece, and pieces
could sit unlabelled until then.

**Known effects:**
- A cancelled submission's label has to be thrown away.
- The printer is on order, and where the label goes on the piece isn't decided yet. Until it arrives,
  the client writes the SKU on a temporary sticker or tag, and prints the labels later using the album's
  captions. The register's list catches anything missing from the album or cancelled since.

**Original rule (superseded by decision 38):** The label originally contained only
the SKU. Build 20 adds the selling price at the client's request. Status comments
in the album are optional notes, and the register remains the record.

### 26. Stay with the Shared Album, not a Shared Library

5 November 2026.

**Decision:** New Product keeps posting to the Shared Album, with the SKU in the caption.

**Why:** Searching for a caption in an iCloud Shared Photo Library didn't work when tested between
the client's and the operator's phones, and search was the reason to move. The album already shows
each photo with its SKU, which the client needs for labels (decision 25).

**Rejected:** *A Shared Library:* besides the failed search, a person can only be in one, everyone in
it can edit and delete everything, and all of it counts against the creator's iCloud storage.

**Known effect:** Photos still can't be found by SKU, so the operator finds them by submitted date.

### 27. Prepare SKU labels as PDFs for NIIMBOT after album sharing

18 November 2026.

The SKU-only content below describes the original release; decision 38 adds
selling prices while preserving the PDF handoff and manual Add/Print steps.

**Decision:** Build 10 adds Prepare SKU label after New Product's album Share
sheet. It generates a PDF containing only the SKU and opens NIIMBOT. The client
still taps Add and completes printing inside NIIMBOT. A separate Print Product
Label shortcut prepares another label for an existing submission without
changing any product, stock or activity records.

**Why:** On the operator's iPhone, PNG Share and Open In both opened NIIMBOT
without loading the image. PDF Open In reached Crop and split with the label
visible, and the operator confirmed it could be added. The clipboard keeps the
album caption until the label option is chosen; only the SKU goes to the printer.
Resolving NIIMBOT's bundle ID at runtime avoids Mac import rebinding an
iPhone-only app to an unrelated Mac app.

**Known effects:** The initial label page is 50 × 30 mm, pending confirmation of
the client's roll. The B1 is with the client in Bangalore. The successful test
establishes PDF import on the operator's phone, not physical printing; dynamic
SKU generation and the complete intake still need iPhone testing before client
handover. Print failures are retried through Print Product Label, not by
resubmitting a product.

### 28. Category plus number replaces every manually typed SKU; share versioned client releases

18 November 2026.

**Decision:** Build 11 changes Work on Product's Move back and Correct prices
branches to the same category menu and number entry already used by New Product,
Update Stock, Fix Product and Print Product Label. Product-list selectors stay
as lists. For example, Dupatta + 4 resolves to `PBS-DUP-004`; nobody needs to
type `PBS-`, the category code or leading zeros. The seven current codes apply;
retired codes are not offered during this catalogue rebuild.

All workflows, including the PDF label actions, are generated from repo source.
The client's four shortcuts are built with her saved folder reference and
staged in a versioned folder beside the shared register, starting with
`shortcuts/client-build-11/`. The package includes installation notes and a file
hash manifest. Operator files and raw folder-reference exports stay local.

**Why:** Sagar requested consistent SKU selection and the same Files-based
client installation used previously. Versioned packages can be reinstalled,
and the source scripts plus documented commands can recreate them. The two
Apple Account folder references remain necessary private inputs; if lost,
each must be recreated on the corresponding phone.

**Known effects:** The operator's installed Work on Product was updated on Mac.
The client package is available in shared iCloud Drive, but installation and
physical printing on her phone/B1 still need confirmation. Installing these
shortcuts does not reset or change the shared product records.

### 29. Browse the register in Shortcuts; keep CSV as an export

20 November 2026.

**Decision:** Build 12 adds status/category browsing and category-plus-number
lookup to the operator's Register shortcut. A selected product has a detail
screen and read-only actions to copy its SKU/link or prepare a label. CSVs and
Numbers remain available under Export to Numbers. JSON files in the shared
folder remain authoritative. No data reset or client shortcut reinstall is
part of this change.

**Why:** Sagar approved a cleaner register interface before launch. Inspecting
one piece should not require rebuilding a spreadsheet. The browser filters
filenames first and reads the selected row only; duplicate status copies use
the same furthest-status precedence as existing workflows.

**Future app constraint:** Product photos stay in the existing Shared Album.
A future native app should use PhotoKit to display thumbnails and store photo
references rather than uploading images to another server. Sagar also rejected
a persistent device-only preview collection: album removal must make the photo
unavailable, not leave a preview or resolve to a personal-library copy. First
investigate direct retrieval from both Register and Work on Product before
considering an app. Separate Apple
accounts require a real-device linking prototype; shared captions and local
photo IDs must not be assumed to provide a reliable cross-account SKU index.

### 30. Preview Shared Album photos through metadata-only SKU links

20 November 2026.

**Decision:** Build 13 adds a shared photo helper to Register and Work on
Product. The operator links a SKU once by choosing its Shared Album photo and
confirming the preview. Save only album name, exact Photos Name and Date Taken
in `photo-links/<sku>.json`. Future previews re-query album membership and
metadata; never upload images, save an independent preview collection, or fall
back to the personal library. Product, stock and activity schemas stay unchanged.

**Evidence:** Sagar's iPhone found all 413 items in Miniatures Available, found
one photo by its extensionless name, and displayed the correct image after the
Quick Look identifier was corrected to `is.workflow.actions.previewdocument`.

**Limits:** Matching metadata is not a globally unique asset ID. Ambiguous
matches require a chooser, missing matches show unavailable, and Photos can
still cache data for display. Album deletion/removal and the complete integrated
link/save/view flow need phone checks. Auto-linking during client intake is
not implemented until cross-account name/date preservation is tested. Album
photo removal does not itself update stock. The client workflows stay unchanged.

### 31. Require a positive file match before previewing a linked photo

20 November 2026.

**Decision:** Build 14 discovers photo links by enumerating existing directories
and exact SKU filenames. It uses an explicit yes/no found flag and validates
album, photo name and date before querying Photos. No link means the operator
can reach Link or change photo without any album lookup.

**Why:** Build 13 failed on the operator's phone before the link menu with an
empty album error. The shared folder had no photo-links directory. Its
missing-file/blank placeholder was not a reliable Has Value test. Regression
checks now execute that first-use path and incomplete-record cases.

### 32. Capture photo links at intake; manual linking is only recovery

20 November 2026.

**Decision:** New Product build 15 captures the first selected photo's exact
Photos Name and Date Taken and assigns the category's configured Shared Album.
It saves a metadata-only photo link automatically, before the Share sheet, and
tells the client which album to post to. The operator should not search and
manually link each new product. Manual linking remains for existing records
and corrections. Sagar requested proposed new album names for testing; all
seven use the Periwinkle - prefix, listed in New Product's documentation.

**Verification boundary:** Sagar can test the complete flow on his own phone
using an operator-account New Product build. A subsequent client-to-operator
test is needed to verify that name/date survive the actual Shared Album upload
and cross-account delivery. No duplicate image store is introduced.

**Lookup correction:** the saved PBS-SAR-001 reference was valid, but build 14
silently missed it because nested loops reused the outer Repeat Item variable.
Build 15 separates folder/file enumeration. The regression harness now models
nested Repeat Item names and reproduced the failure before the fix.

### 33. Compare photo dates at whole-second precision

20 November 2026.

**Decision:** Build 16 ignores fractional seconds in saved/album Date Taken
comparison, retaining exact album, filename and whole-second matching. Saved
metadata keeps its original precision. Distinct errors report no filename
match versus different date metadata. No personal-library fallback or image
copy is introduced.

**Why:** PBS-SAR-006's automatically saved original timestamp has fractional
seconds. A whole-second album copy would be incorrectly excluded by the
millisecond equality check. That case was reproduced and corrected in the
regression harness; the actual album-copy timestamp is still awaiting phone
confirmation. Product submission and linking succeeded independently of preview.

### 34. Confirm the uploaded album asset, not the selected library filename

20 November 2026.

**Evidence:** PBS-SAR-006 intake saved IMG_0499. The actual photo in Periwinkle -
Sarees had a UUID-style name; the operator confirmed that exact-name lookup and
preview worked after removing a pasted line break. Original filename
preservation was therefore not a valid assumption. Fractional-second tolerance
alone could not fix this.

**Decision:** New Product build 17 records the album's existing names before
Share, then identifies newly posted album items and requires client confirmation.
The saved reference uses the posted asset's actual name/date. Unfinished uploads
resume through Fix Product; operator viewing does not silently confirm pending
additions. Metadata snapshots are replaced with small completion markers after
confirmation. There are no extra image copies or servers.

**Recovery:** a user-verified exact shared name can be marked verified_shared_name
for one-time date capture from that album asset. It never falls back to a
personal-library image. This recovers the existing SAR-006 test without resetting
or recreating products. Phone testing of the new complete flow remains required.

### 35. Materialize photo metadata dictionary fields as Text

20 November 2026.

**Decision:** Build 18 inserts explicit Text actions between photo metadata
Get Dictionary Value actions and string comparisons/predicates. Preserve the
existing workflow and references; no relinking or resubmission is required.

**Why:** iPhone imported a source-value If without its comparison value when
its input was an untyped Dictionary Value. The source plist's string parameter
and Python control-flow tests did not establish iOS type inference. The new
regression check rejects direct dictionary-value text conditions, and the
operator will test Register alone before replacing the other workflows.

### 36. Distribute two self-contained role shortcuts; keep source operations modular

20 November 2026.

**Decision:** Build 19 produces Periwinkle - Client and Periwinkle - Operator.
Each has the role's four operations as its first menu. Existing builders remain
independent source modules and are inlined at build time, with one account-bound
root reference and an explicit stop after each branch. There are no Run Shortcut
dependencies and no enclosing repeat loop. One operation runs per launch.

**Why:** Sagar requested fewer tiles and files to install, share and update.
Modular generators avoid maintaining one large workflow by hand, while each
person receives one complete file per role. The operator can install both using
his account reference; only the separately built client-account Client file is
staged in the shared folder. Packaging checks the supplied client reference,
current build and role menu before writing.

**Migration:** Product records, stock history, SKU numbering and metadata-only
photo folders are unchanged. Keep existing operation tiles until the new bundles
pass iPhone checks, then remove only those tiles. Preserve personal shortcuts,
Shared Albums, operational data and a private rollback release. Automated branch
equivalence and signing checks do not replace phone import/runtime or actual
client-to-operator/physical-print testing. See [Role shortcuts](product-operations/role-shortcuts.md).

### 37. Process products one by one with a photo handoff and logged agent updates

22 November 2026.

**Decision:** Sagar invokes add-products in a fresh session. The agent checks NEW
submissions and its own unfinished jobs, asks for one SKU's photo, and completes
that product's image preparation, Shopify listing, Online Store publication and
logged register update before requesting the next photo. Sagar uses the existing
iPhone preview shortcut to paste the requested image and reviews final listings.
No new phone shortcut or Mac Photos export is required for the normal route.

**Ownership:** The JSON register remains authoritative. The controlled
register_ops.py helper now performs operator start/link/publication transitions
with existing event types, archived old rows, row fingerprints and recoverable
transaction intents. It cannot change submitted SKU/prices or stock fields.
This supersedes decision 24's read-only/manual-link boundary for explicit agent
processing runs. Status-only requests remain read-only. No Shopify workflow tags
or second status database are introduced.

**Fresh sessions:** One canonical skill is shared by Claude's .claude entry and
a Codex .agents/skills discovery link. Metadata-only jobs/transactions live in
the shared operations folder. Reuse verified product/media IDs on retry, never
duplicate a product or restock one that may already have sold. The agent session
still needs iCloud file access; an ordinary mobile chat does not gain that access
merely by receiving a photo. Connector-required approvals remain applicable.

**Images and publication:** Built-in image editing can replace manual Gemini
work. Use a faithful 4:5 main image plus a genuine supporting image/detail;
inspect both against the source and never invent unseen product features.
Only mark LIVE after fresh Shopify verification. Keep the client-owned label
printing and separate stock-request workflow. Historical archived SKU matches
remain untouched during Sagar's authorised catalogue rebuild from 001.

**Validation:** Filesystem fixture tests cover row preservation, audit history,
interrupted writes/recovery, stale snapshots, link corrections, invalid receipts
and fresh-session ownership. A complete real image/Shopify batch is not exercised
while changing the skill. See [Agent processing](product-operations/agent-processing.md).

### 38. Print selling prices below SKUs in every label path

22 November 2026.

**Decision:** At the client's request, build 20 uses one shared generator for
New Product's post-share label, Client → Print Product Label and Operator →
Register → Prepare SKU label. The 50 × 30 mm PDF prints the SKU on the first line
and the selling price below, prefixed with ASCII Rs. because the standard Courier
font does not contain a rupee glyph. Cost and status remain excluded. This
supersedes decision 25's no-prices rule and decision 27's SKU-only content.

**Price source:** Intake uses the entered selling price. Reprints use the current
register row, including corrections, rather than the original submission. Invalid
or unsupported price text stops label generation instead of reinterpreting it.
Changing a price requires reprinting the attached physical label. Add and Print
remain manual inside NIIMBOT.

**Live data:** Sagar confirmed PBS-SAR-001 and PBS-SAR-002 are real final entries.
Only the separately identified PBS-SAR-003 dummy and its metadata/activity were
removed after a verified private backup; the two real entries were hash-checked
unchanged. Shared Album deletion remains the user's manual task.

**Evidence:** The client confirmed physical SKU-only printing on the B1. Missing
operator records appeared after opening register/NEW in Files, consistent with
iCloud loading/sync. Neither observation proves the new two-line layout prints;
that must be checked after installing build 20 without creating another product.

### 39. Use editorial product heroes; defer all gifting automation

22 November 2026.

**Decision:** New product processing adds no gift tags or gift-collection
membership, for any category or price. This replaces decision 2's blanket type
and price eligibility. Price tiers alone never establish gift suitability.
Design a separate gifting automation later; keep it as a documented TODO.

**Images:** Apparel storefront heroes use a beautiful adult Indian model
showcasing the actual piece in a restrained premium Indian editorial setting.
Jewellery uses an appropriate model detail; miniatures/home decor use a styled
product scene. Portrait 4:5 is the target. Fabric views and close details are
supporting gallery images. The actual textile/object colour, pattern, border,
shape and included parts remain the factual constraints. A Banarasi style prompt
does not turn another saree into silk, zari or a Banarasi weave.

**Why:** The merchant rejected gift classification and fabric-first storefront
imagery on the first real listing. PBS-SAR-001's two useful detail images were
retained; an Indian-model editorial image was added and moved to the featured
position. Its gift tag was removed, clearing both smart gift collections.

**How to apply:** The canonical add-products skill contains category prompts
and a verified fast path from the first run. Resolve store/collection/location/
publication context once per batch, reuse known API shapes, checkpoint IDs, and
verify actual media order/publication. Explicit live-product corrections change
only the requested fields and never replay intake or initialize inventory again.

### 40. Choose photo-repair albums from the fixed menu

26 November 2026.

**Decision:** Operator build 21 replaces manual album-name entry in Link or
change photo with the seven existing category albums from CATEGORY_ALBUMS.
Register and Work on Product share this flow. The operator still chooses the
actual photo, inspects it and confirms saving its metadata. An empty album
stops without saving. Existing links, including older album names, remain
readable; this update does not migrate records or alter stock. Client build 20
does not need replacing for this Operator-only change.

### 41. Apply supplied shipping averages and hold two sarees for image refinement

29 November 2026.

Sagar supplied category-average shipping weights: Sarees 500 g, Salwar Kameez
750 g, Miniatures and Dupattas 250 g, Jewellery 100 g. Apply these to existing
launch listings and future products. Home Decor stays at its existing weights
until its averages are supplied; readymades remain on hold. These are shipping
averages, not individual measured-weight claims in product descriptions.

At the client's request SAR-004 and SAR-005 are Shopify drafts until their images
are refined. The register uses IN_PROGRESS/manualHold, preserves original
publication time, price, stock, links and media, and excludes them from default
processing. An explicit resume request and approval of the refined gallery are
required before republication. The register helper journals these holds and
supports interruption recovery with fresh Shopify verification.

### 42. Launch with six stocked categories and retain Coming Soon

29 November 2026.

Sagar approved simplifying the launch homepage to the hero, Miniatures shelf,
Wear the Craft, Home Decor shelf and Our Story, while explicitly keeping the
Coming Soon section unchanged. Disable empty material/craft showcases and the
duplicate jewellery editorial, retaining their content for later. Gifting and
Readymades stay deferred; empty Heirloom is hidden. Desktop/mobile header,
Footer Shop and the collection directory expose the six launch categories.

Stage new Shopify menu handles and select them through the reviewed theme PR
so live navigation does not change ahead of merge. Use the already-approved
cream SKZ-004 hero for the Salwar Kameez card. A product-image block setting
keeps this editorial choice in the theme and leaves live collection data intact.

Sagar deferred business/policy identity details while the client arranges them
and will place/pay the MIN-003 live test order himself once ready. Gateway
live mode, real shipping/email delivery and return/credit redemption must be
verified separately; old paid test orders do not establish readiness.

### 43. Use individual Home Decor weights; defer shortcut capture until after launch

29 November 2026.

Home Decor pieces vary too much to share a shipping average. Sagar supplied
HOM-002 850 g, HOM-003 750 g and HOM-004 1,000 g; apply those exact values in
Shopify. HOM-001/005 remain pending. This supersedes decision 41's expectation
of Home Decor averages; other category defaults remain, with explicit per-item
weights taking precedence. The supplied values do not establish whether
packaging is included. Check the packed parcel's weight and dimensions before
courier booking rather than treating Shopify's item weight as billable weight.

After launch, add client weight entry/correction, authoritative register data,
CSV/Numbers columns and the copied album caption. Implementation and phone
rollout are deferred in [Shortcut improvements](product-operations/improvements.md#after-launch-capture-each-products-weight).


### 44. Client-owned Drive galleries, Home Furnishing and editable item weights

8 December 2026.

Sagar authorized implementation of the operations tracker. Use the client-owned
**Periwinkle Operations** shared Drive folder; migrate with a verified private
backup and fresh, separate account references rather than renaming old bindings.
Both roles and the Mac helper switch together after phone checks. Existing
registers, SKU starts, stock, prices, activity and interrupted jobs are preserved.

Home Furnishing uses **HFR**, starting at 001 when unused, for household textiles
including bedding, cushion covers, table linen, curtains and rugs. Home Decor/HOM
continues to cover decorative objects. SKU/category numbering stays editable.
New optional weight entry means **item-only grams**, with explicit kg conversion.
Keep approved category estimates, label them as estimates and allow overrides;
HOM/HFR require individual values rather than an invented category average.
Legacy packaging bases remain unproven; packed weight/dimensions are checked at
dispatch. This implements the capture work deferred by decision 43.

New intake stores all original photos in Drive per SKU/submission, with versioned
manifests and correction history. Shared Albums are optional convenience copies.
The approved generated Shopify hero becomes the gallery cover; draft heroes are
labelled, and source changes invalidate image approval. Generated images never
prove physical product identity. Keep existing identity blocks until verified.

Build 22 became active on 8 December 2026 at 21:17 IST after the client confirmed
SAR-001 cover/original viewing and Sagar confirmed old writers retired and
authorized the switch. The private Mac pointer and both installed account-bound
roles now use Periwinkle Operations without reinstalling. The old folder remains
a retired archive; the cutover preserved all 149 records and 22 prepared galleries.
See the [release and migration guide](product-operations/build-22.md) for backup
and activation evidence and the remaining functional phone-test cases.


### 45. Capture optional client-supplied fabric and material

9 December 2026.

Add optional free-text `material` to Client New Product and current Register rows
for every category. Both roles display/preserve it, exports include it, and
corrections follow the existing NEW-client / any-status-operator boundary.
Missing historic values stay unknown; do not backfill from images or reset data.

Listings disclose supplied wording in a labelled description line; titles use it
when useful. No inferred blend percentages, purity, certification, nickel-free
or hypoallergenic claims. Material entry does not establish allergy suitability.
Recheck current material and the actual Shopify description before publication.
The helper requires `descriptionHtml` in material-bearing verification receipts.

Build 23 requires replacing every writer because build-22 serializers omit the
new field. Prepare signed installers with the same account bindings, confirm
both phone updates, then raise the shared minimum build to 23. Implementation
and automated checks do not substitute for the actual device result. See
[build 23](product-operations/build-23.md).

### 46. Allow existing-product material entry in Shopify Admin

11 December 2026.

Use the pinned merchant-owned product metafield **Fabric / material**
(`custom.material`, single-line text) for client entry on existing Shopify
products. Keep the category-specific material/fabric reference pickers. The
field was created and verified through the Shopify connector; no material
values were inferred or populated.

For later authorized copy updates, read both this field and current Register
`row.material`, reconcile conflicting wording, then disclose the supplied material
without inventing composition claims. Preserve existing handles and other product
state. Metafield entry does not automatically rewrite the listing. See the
[material workflow](product-operations/miniature-size-images.md#material-entry-for-existing-shopify-products).

### 47. Use five pants-styled SKZ views and consistent miniature size guides

11 December 2026.

SKZ visualizations use straight-cut ankle-length pants and five worn views:
hero, side, back, complementary front and seated. Keep model, product details
and styling consistent; retain the unstitched and styling-only disclosures.
An unsupported rear design remains a plain tailoring visualization, never an
invented decorated back. SKZ-001–005 were individually approved and updated,
including iCloud covers matching their verified Shopify featured heroes.

Requested miniature size guides are separate supporting images: centered product,
no props, clear evidence-based dimension arrows, heading “Miniature size guide”
and footer “Dimensions from supplier reference.” Use a truthful client-measurement
footer when that is the actual source; omit unknown axes and scale ratios.
Track exact-image approval separately from verified upload completion. MIN-023
is the first completed guide, with supplier-stated height 14 cm and width 7.5 cm.
See the [size-image tracker](product-operations/miniature-size-images.md) and
[category prompts](../.claude/skills/add-products/references/product-imagery.md).

### 48. Collect the client's product review on the product pages

19 December 2026.

Before launch the client reviews every published product on the storefront and
answers **Looks good** or **Needs changes** in a temporary box on the product
page. Answers are saved on her device and sent in batches, as moderated comments on
one article in a separate **Product review** blog.

**Why:** a theme can't write to products without an app, and contact form emails
can't be read by the Shopify connector. Comments need no app, stay hidden, and can
be read and cleared through the connector. Recording "Looks good" separates
approved products from ones nobody has opened. Batches are needed because Shopify
shows a robot check after repeated comments.

The notes are requests. The operator approves each correction before it is applied
through the **add-products** skill. The box and the blog must both be removed
before the storefront password comes off. See [product-review.md](product-review.md).

### 49. Keep only lookups and photos in the Operator shortcut

26 December 2026.

Operator build 32 has three top-level actions: **Find a product**, **Browse products**
and **View or manage product photos**. An agent does the rest through logged helper
actions, including two it could not do before: correcting any product's price, weight
or material, and completing or rejecting the client's stock requests.

**Why:** the operator used only those three, and already gives other changes to an
agent. This replaces the part of [decision 24](#24-add-products-lists-what-the-register-holds-and-never-tracks-status)
that kept stock changes in the shortcut.

**Speed:** the first fix read all file names in one action instead of several per file. On
the operator's iPhone, build 30 then spent 4.0 of its 4.3 seconds listing the LIVE folder.
Build 31 replaced that listing with `views/lookup.json`, a list of names that the agent
helper rewrites after every change. The photo then loaded in under 0.2 seconds.

An index was first rejected because every phone would have to keep it fresh. That does not
apply here: only the helper moves products into or out of LIVE, and the list never replaces
a record. Find falls back to the folders if the list is missing or wrong.

**Builds now differ by role:** the Client stays on 28 so the client has nothing to
reinstall, and the shared minimum stays at 22. See
[build 32](product-operations/operator-three-actions.md).

**Client, later the same day:** the operator asked for the same lookups in the Client.
[Build 33](product-operations/client-build-33.md) uses them. Flows that save still check
every folder unless the product is on the LIVE list, so an old list cannot send a correction
to an old record or free a used SKU.

### 50. One SKU per colour, listed as one product

28 December 2026.

An item in several colours gets one SKU per colour, in the new Accessory category (`ACC`).
SKUs of the same item share a `colourGroup`, and an agent lists them as one Shopify product
with a Colour picker. This is an exception to one product, one variant.

**Why:** photos, prices, stock and labels already work per SKU, so only New Product needed new
questions. A code such as `PBS-ACC-001-RED` would break the SKU format that the shortcuts,
labels and helpers check. One SKU for all colours would not show how many of each are left.

Only accessories ask for a colour, and only colour is supported, not size. See
[accessories and colours](product-operations/accessory-colours.md).

### 51. Shopify's Fabric field drives the fabric labels and later filters

2 January 2027.

**Decision:** The standard **Fabric** field (`shopify.fabric`) is the one source for the
fabric labels on product pages, and for any fabric filter added later. Product tags and the
free-text `custom.material` field are not used for either.

**Why:** 236 products already had it. It allows several fabrics per product. Each value links to a
base fabric in Shopify's taxonomy, so the Search & Discovery app can group Chanderi Silk
and Tussar Silk under Silk. Tags would need a second list kept in step, and free text
gives one filter value per sentence.

**How to apply:** Choose existing Fabric values on the product, from client-stated fabric only
(decisions 17 and 45). A weave or craft alone, such as Bhujodi, Ikat or Kalamkari, is not a
fabric: ask the client, and leave existing products blank until they answer. For a set,
don't list only the trouser or dupatta fabric, because shoppers read the label as the kurta's.
Value names appear on the site, so keep them clean: no `#`, no duplicates, Title Case.

**New clothing always has a label:** `/add-products` asks for the fabric before it makes images, and
its helper refuses to publish a new saree, suit, dupatta or readymade without one. Products
published before this rule can still return to sale without it.
