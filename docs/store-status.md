# Store status

A living snapshot of the Periwinkle store. For why it is set up this way, see
[decisions.md](decisions.md).

Last updated 2 January 2027. Earlier Register snapshots retain their stated
dates and counts.

**Sarees PBS-SAR-198–202, 2 January 2027.** Published all five sarees on
the Online Store. Each has four reviewed images, one available unit
and a 500 g shipping weight. The featured images match the approved Register
covers. Verified all five entries in Operator Browse and refreshed all five
Visual Register cards.

PBS-SAR-200 passed review on retry. The back view shows the pallu in folds
with alternating Jhoti motifs and all three animal bands. The listing uses
the previously reviewed front, side and seated views.

The audit of 482 active and draft products found no duplicate titles, SKUs or
descriptions, missing product types or weight discrepancies. The five Home Decor
weights match the individual values recorded below.

**Fabric field, 2 January 2027.** Of 420 sarees, dupattas and salwar suits, 239 have
Shopify's Fabric field (`shopify.fabric`) set. The other 181 need the client's answer: 108 have
a Fabric / material line that gives no clear main fabric, mostly a weave or craft, and 73 have no
line at all. No fabric filter is set up yet. See [decision 51](decisions.md). Changes made today:
- Filled from their own descriptions: DUP-006, SAR-018, SAR-197, SKZ-025, SKZ-026, SKZ-028.
- Ten value names tidied, such as `#kimkhab` to Kimkhab and `Mugasilk` to Muga Silk.
- Duplicates merged: SKZ-034 and SAR-037 to Benarasi Silk, DUP-029 to Cotton Silk Blend, and
  SKZ-009's Georgette to Pure Georgette.
- Kurta fabric added: SKZ-015 (Linen, Silk), SKZ-022 and SKZ-024 (Linen).
- Cleared, because the value named only the pants or dupatta: SKZ-061 and SKZ-143 (was Cotton
  Silk Blend), SKZ-078 (Silk) and SKZ-094 (Kota Doria). Ask the client for the kurta fabric.

**Product review blog — 19 December 2026:** created the temporary blog
`product-review` (comments moderated) and its article `notes` through the Shopify
connector. They store the client's pre-launch product review. Neither is in a menu.
See [product-review.md](product-review.md).

**PBS-SAR-024–028 published on 18 December 2026.** Shopify and the Visual
Register were verified for all five sarees. Each listing has four images in
hero, side, back and worn detail order. Each Register cover matches the
Shopify featured image. PBS-SAR-027 reused its checked hero and rear view
after retrying the missing side and detail views. PBS-SAR-028 uses the confirmed
deep maroon material wording. The
[saree imagery guide](../.claude/skills/add-products/references/product-imagery.md#sar--sarees)
records the repeat-count, targeted correction and retry workflow.

**SKZ-001–005 pants correction complete — 11 December 2026:** all five products
now use their individually approved galleries, ordered hero, side, back,
complementary front, seated. A fresh batch query and durable-gallery audit
verified exactly five READY images per product, correct featured heroes and
iCloud covers matching approved hero bytes, with every original source retained.
SKZ-005 featured hero is `gid://shopify/MediaImage/30589169893399`. Its description
retains unstitched/pants-styling disclosure and clarifies the plain rear is an
illustrative tailoring option. No prices, stock, statuses or handles were changed.
Visual Register refreshed (165 rows; unrelated SKZ-007–021 source read timeouts
are reported without gallery changes). Reusable SKZ skill uses five worn views
and straight-cut pants, with a guard against invented tonal decorative texture.
Private batch evidence: `product-ops/local/skz-pants-batch-final-audit.json`.

**PBS-MIN-023 size guide — 11 December 2026:** approved centered, prop-free
size guide uploaded by staged upload and attached third. Fresh Shopify query
verified all three images READY, original featured hero retained, and description
updated to supplier reference dimensions 14 cm high × 7.5 cm wide. Tracker COMPLETE.
Reusable MIN prompt now fixes consistent heading, footer and dimension layout.

**Fabric / material field — 11 December 2026:** created and pinned the merchant-owned
product metafield `custom.material` (single-line text), definition
`gid://shopify/MetafieldDefinition/406283550743`, through the Shopify connector.
Client can enter known composition directly on products. No material values or
listing copy were changed. Later copy updates must reconcile Register differences;
see [material workflow and size-image tracker](product-operations/miniature-size-images.md).

**Legacy catalogue removed:** all 552 obsolete archived products were exported,
cross-checked against the current Register and permanently deleted with explicit
user authorization. At cleanup completion Shopify had 80 ACTIVE, 2 DRAFT and 0 ARCHIVED products;
remaining catalogue details, all 149 Register records and cover links are
unchanged. SAR-004/005 remain drafts. No numbering reset. See the
[cleanup audit](product-operations/legacy-catalogue-cleanup.md); older mentions
of archived legacy listings are historical.

**Shiprocket KYC — 10 December:** Sagar confirms the client's owner account
shows Domestic KYC verified through Aadhaar. His separate operations account
does not have KYC access, explaining the earlier conflicting screen. Record this
as Sagar's owner-account confirmation; no new identity submission was performed.
KYC is cleared from the launch blockers. Real shipping, delivery and return/
store-credit testing remain outstanding.

**Client material correction — build 27, 10 December:** the client confirmed
build 26 installed, but its NEW-only guard stopped material entry on an existing
product. [Build 27](product-operations/build-27.md) allows material correction at
every current status and rereads the current row before saving, preserving
intervening operational changes. Existing Shopify copy still needs an operator
update. Native acceptance is pending; shared minimum remains 22. Earlier release
notes below retain their audit context.

**Retain covers on append — 10 December:** [build 26](product-operations/build-26.md)
keeps the current cover when detail/dimensions photos are added, while marking
the expanded source gallery pending review. Replace/remove still resets it.
MIN-023's history showed a valid cover on 8 December, then a client dimensions
photo appended at 13:09 on 10 December cleared it. Its actual current Shopify
featured hero was verified and relinked, preserving both original hashes and all
row fields. All 80 LIVE manifests now contain cover links. No Shopify writes
were performed. Build 26 includes the material-condition repair and category
controls; native phone retesting remains required.

**Deferred scalability — 10 December:** tracker C13–C15 cover category indexes,
Register pagination and a persistent next-SKU counter. Requirements and future
verification are in [the project backlog](product-operations/improvements.md#scalability--deferred-not-implemented).
These are planning items only: no scalability implementation, storage migration
or counter change is part of the current release.

**Client material correction bug — 10 December:** [build 25](product-operations/build-25.md)
materializes named-variable string conditions through Text. The client screenshot
showed the `rowStatus is not NEW` guard importing with a missing comparison;
this failed before the material save. Prior simulations did not model that iOS
type inference. The 151-test suite now includes the named-variable graph guard
and retains the client NEW-only correction boundary. Both role bundles retain
category controls; no product correction or numbering/settings change is made
by this repair. Client native import/correction retest is pending.

**Category intake controls — 10 December:** [build 24](product-operations/build-24.md)
adds shared New Product permissions. Settings have SAR/MIN/RED paused and
SKZ/DUP/HOM/HFR/JEW enabled. Older build-22 copies ignore this policy: a one-time
replacement is required. Client installation was reported on 10 December;
category pause tests and operator-phone installation are not yet confirmed.
Subsequent toggles need only shared settings. Existing browsing, photo repairs
and management remain available. Build 24 includes the pending material update;
replace both accounts' writers, then raise minimumShortcutBuild to 24 after
confirmation. It stays 22 meanwhile. Saturday's 12 December review does not
automatically reopen categories or release individual blocks.

The client-phone dummy PBS-SKZ-006 was removed on explicit user request: its NEW
row, submission, one original, gallery/history and submission log were privately
backed up and removed from the shared folder. One removal audit event remains.
All other rows, five real SKZ products, settings and SKU starts were unchanged;
Register is back to 149 products. No Shopify listing was linked or modified.
The test captured material and a 750 g estimate; pause tests remain unreported.

**Client correction review — 10 December:** the
[complete client checklist](product-operations/client-fixes.md) records 69 held
products: 13 miniatures, SAR-004/005 for generated-image rework, SAR-009 for missing
sources, and all 53 existing sarees after SAR-010. On Sagar's explicit instruction,
SAR-011–015, SAR-017–022, SAR-024–053 and SAR-055–066 now have blocked agent jobs
and IN_PROGRESS rows. They must be skipped until the client decides between
re-registering verified remaining sarees starting at SAR-011 and repairing each
existing SKU/gallery. Keep later sarees blocked under the same scope until
explicit release. SAR-011's original mixed-gallery finding is retained. No reset,
renumbering, deletion or replacement submission was performed; all 149 records,
80 LIVE rows, galleries, prices and submission identities were preserved.
SAR-004/005 retain their existing manual draft holds and Shopify identities.

**Processing efficiency — 10 December:** add-products now has a 53% shorter
entrypoint by word count, conditional reference loading, compact read-only
queue/current-product context and private full-response evidence capture with
complete API error reporting. See [efficient processing](product-operations/agent-processing.md#efficient-processing-and-resume).
Image fidelity, exact-image approval, fresh stock/source checks, inventory
idempotency, complete Shopify verification and durable cover linking remain
required. No product, shared Register or shortcut was mutated by this skill
maintenance. Actual allowance savings remain unmeasured; image generation
continues to consume usage.

Build 23's optional Fabric / material update is implemented, tested (138 checks),
Apple-signed and staged for both accounts. Device installation/material acceptance
are pending. At that build handoff, the 149 records, 53 LIVE galleries/covers
and shared settings were unchanged; no material was inferred/backfilled and
Shopify was not modified by the build update.
All writers must update before recording material, then the shared minimum build
must be raised to 23 after both-phone confirmation. See
[build 23](product-operations/build-23.md).

Product operations build 22 is active in the client-owned **Periwinkle
Operations** shared folder as of 8 December, 21:17 IST. The client confirmed
SAR-001 cover/original viewing; Sagar authorized switching after old writers were
retired. Both installed roles and Mac helpers use the new root without a
reinstall. The cutover preserved 149 records, 22 galleries, 30 originals and seven
covers; the old folder is a retired archive, with private backups retained.
No Shopify data changed. The [release guide](product-operations/build-22.md)
records activation evidence and the remaining phone-test cases.

By 21:55 IST, all 22 completed photo migrations had their current Shopify hero
linked as the Register cover: seven sarees and five each of SKZ, DUP and JEW,
with all 30 originals preserved. The explicit client-phone demo PBS-SAR-067
was removed from the shared register, including its gallery/images; readable
files were backed up privately. The active register again has 149 records.
Shopify listings were unchanged by this cover/demo cleanup.

By 22:28 IST, PBS-HOM-001–005 had verified Drive galleries and current Shopify
covers linked, preserving their six originals. Photo migration stands at
27 of 53 live products, 36 originals and 27 covers; 26 miniatures remain.
The 149 register rows and Shopify listings were unchanged by this cover linking.

At 23:19 IST on 8 December, live-product photo migration completed: all 53 LIVE
products have verified Drive galleries and current Shopify covers, with 62
originals preserved. The final 26 miniature originals and covers passed checks.
The register remains at 149 products. No Shopify listings, prices, stock or
publication states changed; separate identity blocks/draft holds remain intact.

The 9 December miniature batch is MIN-031–066, frozen as 34 eligible products:
031–035, 037–048 and 050–066. MIN-036/049 stay blocked for missing source photos.
All eligible SKUs have linked complete Drive gallery manifests. PBS-MIN-031 is
LIVE after approval of its exact hero/notebook lifestyle pair. “Burgundy Oval
Miniature Table with Curved Legs” is ₹500 selling / ₹350 cost, stock one and
250 g shipping estimate. Fresh Shopify verification confirmed ACTIVE and Online
Store publication, correct fields and both READY images with the hero featured.
The Register recorded LIVE; its approved durable cover matches Shopify and the
original is retained. [View MIN-031](https://periwinklebysherry.com/products/burgundy-oval-miniature-table-with-curved-legs).

PBS-MIN-032 is LIVE after approval of its exact piano-and-bench hero and notebook
lifestyle pair. “Black Miniature Piano with Pink Bench” is ₹750 selling / ₹250
cost, stock one and 250 g shipping estimate. Fresh Shopify verification confirmed
ACTIVE and Online Store publication, both READY images and the correct featured
hero, variant/settings and Miniatures membership. Its durable approved cover
matches Shopify; the original is retained. [View MIN-032](https://periwinklebysherry.com/products/black-miniature-piano-with-pink-bench).

PR #34 merged on 9 December (267c688); local main is synchronized. The resumed
batch published MIN-033 after explicit approval of its exact hero/lifestyle pair.
“Brown Miniature Bench with Raised Side Shelf” is ₹1,450 selling / ₹950 cost,
stock one and 250 g shipping estimate. Fresh Shopify reads confirmed ACTIVE and
Online Store publication, correct SKU/settings and both READY images with the
approved hero featured. Register recorded LIVE; its approved durable cover matches
Shopify and its original is retained. [View MIN-033](https://periwinklebysherry.com/products/brown-miniature-bench-with-raised-side-shelf).

PBS-MIN-034 is LIVE after approval of exactly two 4:5 portraits: hero and the
corrected portrait notebook lifestyle. Fresh Shopify verification confirmed
ACTIVE and Online Store publication, exactly two READY images at 1122 × 1402,
correct hero, SKU/settings, ₹1,300 selling / ₹670 cost, stock one and 250 g
shipping estimate. The intermediate landscape was never attached or included in
the approved gallery. Register recorded LIVE and its approved durable cover
matches Shopify; the original is retained. [View MIN-034](https://periwinklebysherry.com/products/honey-brown-miniature-chest-with-gold-tone-knobs).

PBS-MIN-035 is LIVE after explicit approval of the exact two 4:5 portrait images.
Fresh Shopify verification confirmed ACTIVE and Online Store publication,
correct hero, SKU/settings, ₹1,850 selling / ₹1,055 cost, stock one and 250 g
shipping estimate. Register recorded LIVE, its approved durable cover matches
Shopify, and one original is preserved. [View MIN-035](https://periwinklebysherry.com/products/reddish-brown-miniature-sideboard-with-gold-tone-handles).

MIN-036 was skipped with its existing block intact. PBS-MIN-037 is LIVE after
explicit approval of the exact chair-pair hero/lifestyle portraits. Fresh Shopify
verification confirmed ACTIVE and Online Store publication, correct hero,
₹750 selling / ₹500 cost, stock one two-chair pair and 250 g estimate. Register
recorded LIVE; its approved durable cover matches Shopify and one original is
preserved. [View MIN-037](https://periwinklebysherry.com/products/brown-miniature-chair-pair-with-ornate-backs).

MIN-038 resumed after interruption using the exact saved source-bound image pair,
then went LIVE after explicit approval. Fresh Shopify verification confirmed
ACTIVE and Online Store publication, two READY 4:5 portraits, correct hero and
SKU/settings, ₹1,950 selling / ₹1,114 cost, stock one and 250 g estimate. Register
recorded LIVE; its approved durable cover matches Shopify and one original is
preserved. [View MIN-038](https://periwinklebysherry.com/products/brown-miniature-five-drawer-chest-with-black-knobs).

PBS-MIN-039 is IN_PROGRESS with agent stage blocked: its sole complete-gallery
source photo cuts off the top of the display cabinet crest. Obtain a full-product
original showing the entire upper ornament through Manage product photos on the
same SKU. No Shopify draft or generated images were created; the current source
is retained. Do not invent the missing outline or silently clear this block.

PBS-MIN-040 is LIVE after approval of its exact two portrait images: “Burgundy
Miniature Side Table with Gold-Tone Pull”, ₹650 selling / ₹400 cost, stock one
and 250 g estimate. ACTIVE and Online Store publication were freshly verified;
the approved durable Register cover matches Shopify's featured media. Both
1122 × 1402 images and the original are preserved. Its
[listing](https://periwinklebysherry.com/products/burgundy-miniature-side-table-with-gold-tone-pull)
retains the source-visible burgundy frame/red front and simple pull without
inferred material/functionality.

PBS-MIN-041 is LIVE after approval of its exact two portrait images: “Brown
Miniature Cabinet with Panel Doors”, ₹1,950 selling / ₹1,125 cost, stock one and
250 g estimate. ACTIVE and Online Store publication were freshly verified, and
the approved durable Register cover matches Shopify's featured media. Both
1122 × 1402 portraits and its original are preserved. Its
[listing](https://periwinklebysherry.com/products/brown-miniature-cabinet-with-panel-doors)
retains the two panel doors, golden-tone knobs and a lower drawer with two
silver-tone pulls without a material or functional claim.

PBS-MIN-042 is LIVE after approval of its exact two portrait images: “Four-Panel
Miniature Screen with Bamboo Motifs”, ₹850 selling / ₹450 cost, stock one and
250 g estimate. ACTIVE and Online Store publication were freshly verified,
and the approved durable Register cover matches Shopify's featured media.
Both 1122 × 1402 portraits and its original are preserved. Its
[listing](https://periwinklebysherry.com/products/four-panel-miniature-screen-with-bamboo-motifs)
retains the four arched panels, black bamboo motifs, ochre fields, pale moon
and patterned lower inserts; bamboo describes the motif, with no material
inferred.

PBS-MIN-043 is LIVE after approval of its exact two portrait images: “Colourful
Miniature House Trio”, ₹1,600 selling / ₹1,065 cost, stock one set and 250 g
estimate. ACTIVE and Online Store publication were freshly verified; the
approved durable Register cover matches Shopify's featured media. Both
1122 × 1402 portraits and its original are preserved. Its
[listing](https://periwinklebysherry.com/products/colourful-miniature-house-trio)
retains the three blue/yellow/orange pieces, original window layouts, roof forms
and four screw-shaped roof details without a material or functional claim.

PBS-MIN-044 is LIVE after approval of the exact hero/corrected lifestyle pair:
“Three-Tier Miniature Flower Stand with Six Pots”, ₹1,350 selling / ₹850 cost,
stock one set and 250 g estimate. ACTIVE and Online Store publication were
freshly verified, and the approved durable Register cover matches Shopify's
featured media. Both 1122 × 1402 portraits and its original are preserved. Its
[listing](https://periwinklebysherry.com/products/three-tier-miniature-flower-stand-with-six-pots)
retains the stand and six sculpted pots in their source positions and colours,
without inferred material. An earlier lifestyle was discarded before upload
for relative scale; only the corrected notebook view is attached.

PBS-MIN-045 is LIVE after approval of its exact two portrait images: “Brown
Miniature Open Dresser with Three Drawers”, ₹1,450 selling / ₹850 cost, stock
one and 250 g estimate. ACTIVE and Online Store publication were freshly
verified; the approved durable Register cover matches Shopify's featured media.
Both 1122 × 1402 portraits and its original are preserved. Its
[listing](https://periwinklebysherry.com/products/brown-miniature-open-dresser-with-three-drawers)
retains the open bays, planked back, scalloped trim, three drawers/black knobs,
turned front supports and low shelf without a material or functional claim.

PBS-MIN-046 is IN_PROGRESS with agent stage blocked: its only source is badly
out of focus and packaging obscures part of the miniature haunted house's right
side. Defining window, ghost and pumpkin details cannot be verified for faithful
generation. Obtain a sharp full-product photo showing the entire house and base
through Manage product photos on this same SKU. No Shopify draft or generated
images were created. MIN-036/039/049 also remain blocked.

PBS-MIN-047 is LIVE after approval of its exact two portrait images: “Miniature
Yellow Flower Pot Pair on Orange Tray”, ₹350 selling / ₹250 cost, stock one set
and 250 g estimate. ACTIVE and Online Store publication were freshly verified;
the approved durable Register cover matches Shopify's featured media. Both
1122 × 1402 portraits and its original are preserved. Its
[listing](https://periwinklebysherry.com/products/miniature-yellow-flower-pot-pair-on-orange-tray)
retains the two white ribbed pots, sculpted yellow flowers, green leaves and
orange tray without inferred material or live-plant claims.

PBS-MIN-048 is LIVE after approval of its exact two portrait images: “Seven-Piece
Miniature Blue Floral Display Set”, ₹1,650 selling / ₹1,050 cost, stock one set
and 250 g estimate. ACTIVE and Online Store publication were freshly verified;
the approved durable Register cover matches Shopify's featured media. Both
1122 × 1402 portraits and its original are preserved. Its
[listing](https://periwinklebysherry.com/products/seven-piece-miniature-blue-floral-display-set)
retains seven white/blue floral pieces and their visible motifs without inferred
material or tableware-use claims.

PBS-MIN-050 is LIVE after approval of its exact hero/corrected lifestyle pair:
“Brown Miniature Display Hutch with Scalloped Crest”, ₹1,500 selling / ₹950
cost, stock one and 250 g estimate. ACTIVE and Online Store publication were
freshly verified; the approved durable Register cover matches Shopify's featured
media. Both 1122 × 1402 portraits and its original are preserved. Its
[listing](https://periwinklebysherry.com/products/brown-miniature-display-hutch-with-scalloped-crest)
retains the complete crest, twin finials, clear-front doors, columns, drawer and
lower panel doors without a material or functional claim. The initial lifestyle
was discarded before upload; only the corrected notebook view is attached.

PBS-MIN-051 remains blocked after reviewing Sagar's crop of the middle floral
upholstered seat with attached side table. The crop isolates the intended piece,
but still cuts off the highest central crest at the top edge. A complete photo
with margin above the crest is needed; both originals and gallery history are
preserved. No Shopify draft or generated images exist. Preserve Sagar's wording
(“probably the middle chair”) during identity review.

Sagar explicitly confirmed that all bottles shown for PBS-MIN-052 are included
for ₹650. Its sold-unit block was cleared and the complete 21-bottle set resumed
under the existing SKU/submission. The confirmation is retained with processing
evidence; there is no per-bottle variant or per-bottle price.
Its listing, [“21-Piece Pastel Miniature Bottle Set”](https://periwinklebysherry.com/products/21-piece-pastel-miniature-bottle-set),
is now LIVE after approval of the exact pair, at ₹650 selling / ₹320 cost,
with stock one complete set and 250 g category estimate. Exactly two
1122 × 1402 portraits are attached: the
corrected hero and notebook lifestyle, each showing 21 bottles (five aqua,
four green, four yellow and eight lavender/pink). The generated hero is saved
as the approved Register cover; its media ID matches Shopify's featured media.
ACTIVE and Online Store publication were freshly verified. The original remains
preserved; inventory was not reinitialized on publication.

PBS-MIN-053 is LIVE after approval of its exact two portrait images: “Striped
Miniature Fish with Red Fins”, ₹410 selling / ₹204 cost, stock one and 250 g
estimate. ACTIVE and Online Store publication were freshly verified; the
approved durable Register cover matches Shopify's featured media. Both
1122 × 1402 portraits and its original are preserved. Its
[listing](https://periwinklebysherry.com/products/striped-miniature-fish-with-red-fins)
retains the curved silhouette, coloured ribbons, red fins, black eye and
translucent/white appearance without an inferred material claim.

PBS-MIN-054 is blocked: its sole source is badly out of focus and shows multiple
red, blue and green birds, with additional pieces partly cropped. Need a sharp
complete photo and confirmation of which bird(s) the ₹599 SKU includes. Its
original is preserved; no Shopify draft or generated images exist.

PBS-MIN-055 is LIVE after approval of its exact pair:
[“Green Miniature Duck with Striped Tail”](https://periwinklebysherry.com/products/green-miniature-duck-with-striped-tail),
₹475 selling / ₹375 cost, stock one and 250 g category estimate. ACTIVE and
Online Store publication were freshly verified. Exactly two 1122 × 1402
portraits remain attached: stone-surface hero and wider wooden desk lifestyle
with one taller plain notebook. Its approved durable Register cover matches
Shopify's featured media; its original is preserved. No material claim was
inferred, and inventory was not reinitialized on publication.

PBS-MIN-056 is LIVE after approval of its exact pair:
[“Colourful Miniature Rooster Pair”](https://periwinklebysherry.com/products/colourful-miniature-rooster-pair),
₹1,150 selling / ₹750 cost, stock one pair and 250 g category estimate. ACTIVE
and Online Store publication were freshly verified. Its listing has exactly
two 1122 × 1402 portraits: the hero and corrected wider
wooden-desk lifestyle with one taller plain notebook. The first lifestyle was
discarded before upload because it was too close. Both roosters, their tall
turquoise/clear tails, stripes, combs, beaks and feet are preserved without an
inferred material claim. Its approved durable Register cover matches Shopify's
featured media; the original is retained and inventory was not reinitialized.

PBS-MIN-057 is LIVE after approval of its exact pair:
[“Clear and Green Miniature Rabbit”](https://periwinklebysherry.com/products/clear-and-green-miniature-rabbit),
₹500 selling / ₹350 cost, stock one and 250 g category estimate. ACTIVE and
Online Store publication were freshly verified. Its listing has exactly two
1122 × 1402 portraits: neutral stone hero and wider wooden-desk
lifestyle with one separate taller plain notebook. The clear-looking seated
body, swept-back green-accented ears and curved green tail are retained without
an inferred material claim. Its approved durable Register cover matches Shopify's
featured media; its original remains preserved and inventory was not reinitialized.

PBS-MIN-058 is LIVE after approval of its exact pair:
[“Blue Miniature Bird with Orange Beak”](https://periwinklebysherry.com/products/blue-miniature-bird-with-orange-beak),
₹350 selling / ₹200 cost, stock one and 250 g category estimate. ACTIVE and
Online Store publication were freshly verified. Its listing has exactly two
1122 × 1402 portraits: neutral stone hero and wider wooden-desk
lifestyle with one separate taller plain notebook. Its blue rounded silhouette,
orange beak and pale raised tail are preserved without added feather markings
or an inferred material claim. Its approved durable Register cover matches
Shopify's featured media; its original remains preserved and inventory was not
reinitialized on publication.

PBS-MIN-059 is blocked: the source shows six different gold-tone/dark miniature
objects on one display board, without establishing whether ₹1,050 includes all
six or selected piece(s). Await explicit sold-contents confirmation for this
same SKU. Its original is preserved; no generated images or Shopify draft exist.

PBS-MIN-060 is LIVE after approval of its exact pair:
[“Miniature Vintage-Style Iron with Yellow Handle”](https://periwinklebysherry.com/products/miniature-vintage-style-iron-with-yellow-handle),
₹400 selling / ₹250 cost, stock one and 250 g category estimate. ACTIVE and
Online Store publication were freshly verified. Its listing has exactly two
1122 × 1402 portraits: neutral stone hero and
wider wooden-desk lifestyle with one separate taller plain notebook. The yellow
grip, ornate dark supports, gold-tone body, side arches and upper vents are
retained without a material, actual-age or working-function claim. Its approved
durable Register cover matches Shopify's featured media; its original is
preserved and inventory was not reinitialized on publication.

Sagar confirmed all four PBS-MIN-061 vases are included for ₹450. The exact
reply is retained with the current source revision/hashes in processing evidence.
The sold-contents ambiguity is resolved. It remains blocked only for a sharper
photo: the existing original still blurs the yellow vase's pattern and rim
details. No new source was supplied with the confirmation. Its original is
retained; no generated images or Shopify draft exist.

PBS-MIN-062 is LIVE after approval of its exact pair:
[“Red Speckled Miniature Cookware Set”](https://periwinklebysherry.com/products/red-speckled-miniature-cookware-set),
₹600 selling / ₹400 cost, stock one set and 250 g category estimate. ACTIVE and
Online Store publication were freshly verified. Its listing has exactly two
1122 × 1402 portraits: neutral stone hero and wider
wooden-desk lifestyle with one separate taller plain notebook. The coordinated
group retains three long-handled pans and one two-handled pot, each shown with
its matching red-and-white speckled lid. No extra pieces, material or cooking-use
claims were added. Its approved durable Register cover matches Shopify's featured
media; its original is preserved and inventory was not reinitialized.

PBS-MIN-063 is LIVE after approval of its exact pair:
[“Gold-Tone Miniature Pagoda House Pair”](https://periwinklebysherry.com/products/gold-tone-miniature-pagoda-house-pair),
₹450 selling / ₹350 cost, stock one pair and 250 g category estimate. ACTIVE and
Online Store publication were freshly verified. Its listing has exactly two
1122 × 1402 portraits: neutral stone hero and wider wooden
desk lifestyle with one separate taller plain notebook. Both houses retain their
layered tiled roofs, upturned corners, pointed finials and decorative bases.
No material, origin or historical-age claim was inferred. Its approved durable
Register cover matches Shopify's featured media; its original is preserved.
Inventory was not reinitialized on publication.

PBS-MIN-064 is LIVE after approval of its exact pair:
[“Gold-Tone Miniature Rotary Telephone”](https://periwinklebysherry.com/products/gold-tone-miniature-rotary-telephone),
₹550 selling / ₹300 cost, stock one and 250 g category estimate. ACTIVE and
Online Store publication were freshly verified. Its gallery
has exactly two 1122 × 1402 portraits: neutral stone hero and wider wooden-desk
lifestyle with one separate taller plain notebook. Its horizontal receiver,
ornate cradle, visible numbered dial, fluted wall and geometric patterned base
are retained without adding a cord or functional/material/actual-age claims.
Its approved durable Register cover matches Shopify's featured media; its
original is preserved. Inventory was not reinitialized on publication.

PBS-MIN-065 is LIVE after approval of its exact pair:
[“Gold-Tone Miniature Lidded Pot with Scrollwork”](https://periwinklebysherry.com/products/gold-tone-miniature-lidded-pot-with-scrollwork),
₹500 selling / ₹350 cost, stock one and 250 g category estimate. ACTIVE and
Online Store publication were freshly verified. Its gallery has exactly two
1122 × 1402 portraits: neutral stone hero
and a distinctly wider cream-desk lifestyle with one separate taller plain
notebook. The low rounded body, scrollwork lid and central knob, curled handles,
dark recessed details and geometric side band remain visible at the supported
top three-quarter view. No material, age or functional-use claim was inferred.
Its approved durable Register cover matches Shopify's featured media; its
original is preserved. Inventory was not reinitialized on publication.

PBS-MIN-066 is blocked: its single original shows the complete gold-tone round
lidded bowl, but the floral openwork lid, central knob and patterned side wall
are too out of focus for faithful generation. Need a sharp full-product photo
through Manage product photos on this same SKU. The original is preserved;
no generated images or Shopify draft were created.

The frozen MIN-031–066 batch is exhausted: 27 products are now LIVE with approved
durable covers. Nine remain blocked: MIN-036/039/046/049/051/054/059/061/066.
No products remain awaiting approval or preparation in this batch. For MIN-061,
all four vases at ₹450 are already confirmed; only the sharper photo is pending.

Cover completion is
explicit in the skill; no separate manual linking step is needed. The visual
Register was refreshed; later iCloud source-download delays are recorded without
removing galleries or changing their status. Recovery/scaffolding docs now cover
the client-owned Drive root; [backup recommendations](product-operations/backup.md)
are documented, with scheduling/remote backup/restore acceptance not yet deployed.

The 8 December five-saree batch is SAR-009–013. SAR-009 remains IN_PROGRESS
with agent stage blocked because Sagar cannot find its album source images; await
confirmed usable photos and do not revisit it within this batch. SAR-010 is LIVE.
PBS-SAR-011 is IN_PROGRESS with agent stage blocked at ₹13,999 selling / ₹9,000
cost: its eight supplied photos are all album-labelled SAR-011 but show two
visually distinct design groups. Await client verification against the physical
piece and its label; do not infer either group belongs to SAR-012. No current or
legacy Shopify SKU match was found. On 10 December, SAR-012/013 and every other
existing saree after SAR-010 were explicitly blocked pending the group review
described above. The frozen batch record is retained in ignored local processing
metadata; it must not resume these rows before that review is resolved.

On 8 December, PBS-SAR-010 completed intake after Sagar approved its exact
four-image gallery (“Approved”). Shopify ACTIVE and Online Store publication true
were verified; POS publication is false. The helper recorded LIVE at 12:08:01 IST.
“Blue Violet Motif Saree with Teal Floral Pallu” is ₹13,000 selling / ₹9,000 cost,
stock one, 500 g shipping weight, with Blue category value and Periwinkle Sarees
membership. Four READY media are ordered hero, side, back, seated worn view; hero
is featured. Product URL:
https://periwinklebysherry.com/products/blue-violet-motif-saree-with-teal-floral-pallu.
The archived legacy PBS/sar/010 remains unchanged. The fresh 53-product active
catalogue audit found no duplicate titles, descriptions or SKUs, no blank product
types/SKUs, correct category shipping defaults and no missing Home Decor weights.
No pending transaction or out-of-stock request affected SAR-010 at publication.
Approval, ordered hashes, media IDs and verification receipt remain local; completed
job source/generated workspace images were cleaned after verification. Physical
label printing and dispatch weight/dimensions checks remain client actions.

On 8 December, PBS-SAR-008 completed intake after Sagar approved its exact
four-image gallery (“Approved”). Shopify ACTIVE and Online Store publication true
were verified; POS publication is false. The helper recorded LIVE at 11:41:27 IST.
“Slate Grey Motif Saree with Multicoloured Pallu” is ₹24,000 selling / ₹19,000 cost,
stock one, 500 g shipping weight, with Grey category value and Periwinkle Sarees
membership. READY images are ordered hero, side, back, seated worn view; hero is
featured. The side view was corrected to keep triangular teeth on the grey body
border and plain dark edging on the patterned pallu; fringe is confined to its
terminal edge. Product URL:
https://periwinklebysherry.com/products/slate-grey-motif-saree-with-multicoloured-pallu.
The archived legacy pbs/sar/008 remains unchanged. The fresh 52-product active
catalogue audit found no duplicate titles, descriptions or SKUs, no blank product
types/SKUs, correct category shipping defaults and no missing Home Decor weights.
No pending transaction or out-of-stock request affected SAR-008 at publication.
Approval, ordered hashes, media IDs and verification receipt are retained locally;
temporary workspace source/generated images were cleaned after verified publication.
Physical label printing and dispatch weight/dimensions checks remain client actions.

On 5 December, PBS-SAR-007 completed intake after Sagar approved its exact
four-image gallery (“Approved”). Shopify ACTIVE and Online Store publication true
were verified; POS publication is false. The helper recorded LIVE at 13:53:59 IST.
“Royal Blue Motif Saree with Red Floral Pallu” is ₹13,000 selling / ₹9,000 cost,
stock one, 500 g shipping weight, with Blue/Red category values and Periwinkle
Sarees membership. READY images are ordered hero, side, back, seated worn view;
hero is featured. The initial reversed pallu layout was rejected and corrected
before deriving final images; the approved pallu ends in red. Product URL:
https://periwinklebysherry.com/products/royal-blue-motif-saree-with-red-floral-pallu.
The fresh 51-product active catalogue audit found no duplicate titles, descriptions
or SKUs, no blank product types/SKUs, correct category shipping defaults and no
missing Home Decor weights. This invocation covered only SAR-007. Its preflight
found 97 queued products, so 96 remain after this publication, including the four
existing blocked miniature jobs; SAR-004/005 remain on manual hold. Preflight found
no pending transactions/stock requests or register problems. Approval, ordered
hashes, media IDs and verification receipt are retained locally; temporary
workspace image copies were cleaned after verified publication. Physical label
printing and dispatch weight/dimensions checks remain client actions.

On 5 December, PBS-SAR-006 completed intake after Sagar approved its exact
four-image gallery (“Approved”). Shopify ACTIVE and Online Store publication
true were verified; POS publication is false. The register helper recorded LIVE
at 12:44:34 IST. “Black Motif Saree with Deep Red Paisley Pallu” is ₹15,999 selling /
₹9,000 cost, stock one, 500 g shipping weight, with Black/Red category values and
Periwinkle Sarees membership. READY images are ordered hero, side, back, seated
worn view, with the hero featured. Product URL:
https://periwinklebysherry.com/products/black-motif-saree-with-deep-red-paisley-pallu.
The archived historical PBS-SAR-006 remains unchanged. The fresh 50-product active
catalogue audit found no duplicate titles, descriptions or SKUs, no blank product
types/SKUs, correct category shipping defaults and no missing Home Decor weights.
The remaining queue is 82 products, including the four existing blocked miniature
jobs; SAR-004/005 remain on manual hold. This invocation covered only SAR-006.
Approved-gallery evidence, IDs, hashes and publication receipt are retained locally;
temporary source/generated workspace image copies were cleaned after verification.
Physical label printing and dispatch weight/dimensions checks remain client actions.

PR #33 is merged (1272c1a). Fresh MAIN theme file reads and its mobile rendering
verified the launch menus/homepage/header changes deployed. Razorpay is active
with test mode **off**, saved and rechecked after reload; automatic capture is
configured. PBS1003 on 30 November passed live payment and refund processing:
test:false, successful non-manual Razorpay SALE and REFUND of ₹1,499, Shopify
REFUNDED and FULFILLMENT_NOT_REQUIRED. MIN-003 available stock went 1 → 0 → 1.
Sagar confirmed order-email inbox receipt and refund-initiation emails from
Shopify and Razorpay. Actual buyer payment-account credit and merchant settlement
remain unverified. PBS1003 imported into Shiprocket as prepaid ₹1,499 with the
Bengaluru pickup and no AWB. With Sagar's explicit approval, cancelled that
unshipped entry only in Shiprocket; CANCELED and success toast verified. Channel
cancellation was unchecked; Shopify remains REFUNDED/cancelledAt:null, stock 1.
Actual shipping/returns remain untested. Store-credit visibility/spend
is enabled, seven-day return rules are configured, and self-serve Return/Cancel
buttons remain off. Shopify now reports sender-domain **Authenticated**, managed
by GoDaddy, with DNS records updated globally. Notifications shows
support@periwinklebysherry.com with no earlier Unverified warning or resend
prompt. Public DNS reads verified all six required CNAME targets; Microsoft MX,
root SPF and DMARC remain present. Order-confirmation and refund-initiation
notification receipt are verified; tracking notification delivery remains untested.
Shiprocket is now accessible after Sagar logged in on 30 November. The Periwinkle
Shopify channel is Connected/enabled with all-unfulfilled-order fetching and a
recent order sync; wallet displays ₹500. Sagar confirmed Bengaluru 560066 as the
dispatch origin. Sagar saved/verified “Periwinkle Bengaluru Warehouse”; fresh
Shiprocket UI shows VERIFIED, active and Pickup Available. Bengaluru is now
PRIMARY after “Primary Address Updated”; Cuttack is retained as a secondary pickup.
On 10 December Sagar checked the client's owner account and confirmed Domestic
KYC shows Aadhaar verified. His separate operations account lacks KYC access,
explaining the earlier homepage/detail mismatch seen on 30 Nov and 3 Dec. This
confirmation is user-reported from the owner account, not independently inspected
by the agent. No repeat KYC submission is needed and no Aadhaar/OTP was entered
by the agent. GST registration/tax facts remain a separate client-policy item.
Billing has a saved payment method and paid bills, but shows
an India billing-address-format warning.

SAR-004 and SAR-005 are DRAFT and verified unavailable on the Online Store at
the client's request, pending refined images. The register records them as
IN_PROGRESS with manual holds, excluded from default batches until explicitly
resumed. Existing images, links, original publication times, prices and stock
were preserved. The current saleable set is 53: seven Sarees, twenty-six Miniatures
and five each of Salwar Suit Sets, Dupattas, Jewellery and Home Decor.

On 2 December, PBS-MIN-006, PBS-MIN-008–014, PBS-MIN-017–018 and PBS-MIN-020–030 completed intake through
approval, Online Store publication and logged register LIVE transitions. All have
a verified hero followed by a notebook tabletop lifestyle image and 250 g shipping
weight. The miniature prompt now requires this two-image approach and disclosure
of illustrative scale when dimensions are unmeasured. MIN-009 is ₹650 for its
three-piece vase set; MIN-010 is ₹400 for its pair. MIN-013 is ₹950, cost ₹650,
stock one, with the approved desk gallery and hero featured. The fresh 49-product
active-catalogue audit found no duplicate titles, SKUs or descriptions, no blank
product types/SKUs, correct category averages and no missing Home Decor weights.

Blocked products stay IN_PROGRESS in the register with blocked agent jobs and
saved reasons; future batches must report and skip them until resolved. The
[client correction checklist](product-operations/client-fixes.md) is the complete
current list; the earlier individual findings below are retained for history:

- PBS-MIN-007: album photo duplicates MIN-006; await client photo/SKU correction.
- PBS-MIN-015: album photo duplicates MIN-013; await client photo/SKU correction.
- PBS-MIN-016: source photo cannot be found; await a confirmed usable photo.
- PBS-MIN-019: source photo unavailable in the album; await a confirmed usable photo.
- PBS-MIN-036: user cannot find its source image in the album; await the client’s
  confirmed usable photos. Blocked on 9 December 2026; resume after resolution.
- PBS-MIN-049: source image is also missing from the album; await the client’s
  confirmed usable photos. Blocked on 9 December 2026; resume after resolution.
- PBS-SAR-009: source images cannot be found in the album; await confirmed usable photos.
- PBS-SAR-011: mixed-looking design groups under one album SKU; await verified physical-product/photo-gallery identity.

PBS-MIN-014 is LIVE after approval: white miniature display cabinet, ₹2,100
selling price / ₹1,200 cost, stock one, 250 g shipping weight, hero then notebook
lifestyle images READY, correct hero featured, and Online Store publication true.
The helper recorded LIVE. PBS-MIN-017 is also LIVE after approval: brown miniature
rocking chair, ₹925 selling price / ₹461 cost, stock one, 250 g shipping weight,
hero then notebook lifestyle images READY, correct hero featured and Online Store
publication true. PBS-MIN-018 is also LIVE after approval: rustic house miniature
with grey tiled roof, ₹650 selling price / ₹345 cost, stock one, 250 g shipping
weight, approved hero then notebook lifestyle images READY, correct hero featured
and Online Store publication true. The helper recorded LIVE. PBS-MIN-020 is
also LIVE after approval: red typewriter-shaped decorative
miniature, ₹2,200 selling price / ₹1,200 cost, stock one, 250 g shipping weight,
approved hero then notebook lifestyle images READY, correct hero featured and
Online Store publication true. The helper recorded LIVE. PBS-MIN-021 is
also LIVE after approval: cream miniature vase with blue fish
motif, ₹499 selling price / ₹350 cost, stock one, 250 g shipping weight, hero then
approved notebook lifestyle images READY, correct hero featured and Online Store
publication true. The helper recorded LIVE. PBS-MIN-022 is also LIVE after approval:
cream floral cat teapot miniature, ₹625 selling price / ₹350 cost, stock one,
250 g shipping weight, approved hero then notebook lifestyle images READY,
correct hero featured and Online Store publication true. The helper recorded LIVE.
PBS-MIN-023 is also LIVE after approval: pale blue ornate
display cabinet miniature, ₹2,200 selling price / ₹1,150 cost, stock one, 250 g
shipping weight, approved hero then notebook lifestyle images READY, correct hero
featured and Online Store publication true. The helper recorded LIVE. PBS-MIN-024
is also LIVE after approval: brown hutch cabinet miniature
with clear-front upper doors, ₹1,658 selling price / ₹843 cost, stock one, 250 g
shipping weight, approved hero then notebook lifestyle images READY, correct hero
featured and Online Store publication true. The helper recorded LIVE. PBS-MIN-025
is also LIVE after approval: brown tree-house miniature with
turquoise door, ₹1,550 selling price / ₹875 cost, stock one, 250 g shipping weight,
approved hero then notebook lifestyle images READY, correct hero featured and
Online Store publication true. The helper recorded LIVE. PBS-MIN-026 is
also LIVE after approval: bridge and pavilion miniature set
of three. Sagar confirmed ₹725 covers one bridge and two pavilions (₹500 cost),
stock one set, 250 g shipping weight, approved hero then notebook lifestyle images
READY, correct hero featured and Online Store publication true. The helper recorded
LIVE. PBS-MIN-027 is also LIVE after approval: blue and white
building miniature set of seven. Sagar confirmed ₹650 covers all seven pieces
(₹400 cost), stock one set, 250 g shipping weight, approved hero then notebook
lifestyle images READY, correct hero featured and Online Store publication true.
The helper recorded LIVE. PBS-MIN-028 is also LIVE after approval:
vintage-style miniature set of four. Sagar confirmed ₹550 covers the camera,
fan, gramophone and lamp (₹400 cost), and identified the black-and-silver piece as
a camera. Stock one set, 250 g shipping weight, approved hero then notebook lifestyle
images READY, correct hero featured and Online Store publication true. The helper
recorded LIVE. PBS-MIN-029 is also LIVE after approval:
reddish-brown sideboard miniature, ₹2,600 selling price / ₹1,300 cost, stock one,
250 g shipping weight, approved hero then notebook lifestyle images READY, correct
hero featured and Online Store publication true. The helper recorded LIVE.
PBS-MIN-030 is also LIVE after approval: reddish-brown hutch
miniature with crescent details, ₹2,400 selling price / ₹1,449 cost, stock one,
250 g shipping weight, approved hero then notebook lifestyle images READY, correct
hero featured and Online Store publication true. The helper recorded LIVE. The
requested intake through MIN-030 is complete; blocked jobs above await corrections.

Shipping averages supplied by Sagar are applied to all 46 non-Home-Decor
launch variants below, including the two draft sarees:

| Category | Average shipping weight | Products updated |
|---|---|---|
| Sarees | 500 g | 5 |
| Salwar Kameez | 750 g | 5 |
| Miniatures | 250 g | 26 |
| Dupattas | 250 g | 5 |
| Jewellery | 100 g | 5 |
| Home Decor | Individual weights; see below | 5 of 5 |

Individual Home Decor weights supplied and read back from Shopify on 29 November
and 2 December (HOM-001/005 supplied on 2 December):

| SKU | Weight |
|---|---|
| PBS-HOM-001 | 1,000 g |
| PBS-HOM-002 | 850 g |
| PBS-HOM-003 | 750 g |
| PBS-HOM-004 | 1,000 g |
| PBS-HOM-005 | 1,000 g |

Use individual values for Home Decor, not a category average. HOM-001 and
HOM-005 previously had zero weight; both were updated to 1,000 g on 2 December.
Fresh before/after reads verified their prices, costs, stock, tracking/shipping
settings, gallery IDs/order, original publication times and Online Store
publication were preserved. Packaging inclusion is unconfirmed: confirm packed
weight and dimensions before courier booking. Post-launch client weight intake,
register/CSV columns and copied-caption changes are in
[Shortcut improvements](product-operations/improvements.md#after-launch-capture-each-products-weight).

Fresh before/after checks verified only the requested weights and two statuses
changed; prices, costs, stock, content, gallery IDs/order and other publication
states were preserved. Future listings use these defaults; no measured product
weight claim was added to storefront descriptions. All 77 shortcut/register
checks passed, including draft-hold preservation and interruption recovery.

On 26 November the requested MIN-003–005 batch completed. That Shopify/register audit
verified all 30 launch products ACTIVE and published to Online Store: five each
of Sarees, Salwar Suit Sets, Dupattas, Jewellery, Home Decor and Miniatures.
Prices, costs and canonical links match the register; all have one default
variant, tracked inventory with DENY overselling, non-taxable/shippable settings,
taxonomy, READY media and the hero featured. There are no duplicate or blank
SKUs, duplicate titles, reused full descriptions, missing product types,
register conflicts or pending transactions. All 30 weights remain zero pending
actual category averages. The accidental MIN-007 IN_STOCK request was subsequently
rejected at Sagar's request, logged and removed from pending; its original was
archived and the product's NEW/IN_STOCK state was preserved. No stock requests
remain pending.
MIN-006–018 remain NEW and outside this completed batch. Readymades are on hold.

PBS-MIN-005 was published on 26 November after Sagar approved its rabbit-and-pram
hero and notebook lifestyle image. Fresh Shopify reads verified ACTIVE, Online
Store publication true, Point of Sale false, price ₹2,200, cost ₹1,200, one tracked
piece, Decor taxonomy, Miniature type, only Miniatures collection membership,
plain colour references and no gift tags. Both images are READY in the approved
order with the hero featured. The closed miniature is depicted without invented
interior, capacity or material claims; lifestyle scale is disclosed as illustrative.
Its canonical link and LIVE status were logged.

PBS-MIN-004 was published on 26 November after Sagar approved its turquoise
rocking-horse hero and notebook lifestyle image. Fresh Shopify reads verified
ACTIVE, Online Store publication true, Point of Sale false, price ₹1,350, cost
₹850, one tracked piece, DENY overselling, non-taxable/shippable, Decor taxonomy,
Miniature type, only Miniatures collection membership, colour references and no
gift tags. Both images are READY in the approved order with the hero featured.
The illustrative lifestyle scale is disclosed without measured dimensions or
unsupported material/mechanism claims. Canonical link and LIVE status were
logged. MIN-005 is the final product in this batch; its completion will bring
the launch catalogue from 29 to 30. Readymades remain on hold.

PBS-MIN-003 was published on 26 November after Sagar approved its blue-bird
hero and notebook lifestyle image. Fresh Shopify reads verified ACTIVE, Online
Store publication true, Point of Sale false, price ₹1,250, cost ₹850, one tracked
piece, DENY overselling, non-taxable/shippable, Decor taxonomy, Miniature type,
only Miniatures collection membership, colour references and no gift tags.
Both images are READY in the approved order with the hero featured. Lifestyle
scale is disclosed as illustrative, with no measured dimensions or unsupported
material/mechanism claims. Canonical link and LIVE status were logged; the
archived legacy MIN-003 remains untouched. The new batch is limited to
MIN-003–005, with readymades on hold. MIN-004 and MIN-005 remain; completion
would bring the then-current 28 launch products to 30, five in each of six categories.

PBS-MIN-002 was published on 26 November after Sagar approved the cobalt-blue
bottle hero and notebook lifestyle image. Fresh Shopify reads verified ACTIVE,
Online Store publication true, Point of Sale false, price ₹1,300, cost ₹627,
one tracked piece, DENY overselling, non-taxable/shippable, Decor taxonomy,
Miniature product type, only Miniatures collection membership and no gift tags.
Both media are READY in the approved order with the hero featured. The listing
discloses illustrative lifestyle scale without measured dimensions or unverified
perfume/material claims. Its canonical link and LIVE status were logged; the
archived legacy MIN-002 remains untouched. Sagar requested stopping after this
product; MIN-003 and MIN-004 remain unstarted in the frozen batch.

PBS-MIN-001 was published on 26 November after Sagar approved the macro hero
and notebook lifestyle image. Sagar explicitly requested an estimated scale;
the listing discloses the lifestyle scale as illustrative and states no measured
dimensions. Fresh Shopify reads verified ACTIVE, Online Store publication true,
Point of Sale false, price ₹2,100, cost ₹1,400, one tracked piece, DENY overselling,
non-taxable/shippable, Decor taxonomy, Miniature product type, only Miniatures
collection membership, colour references and no gift tags. Both media are READY
with the hero featured, and the canonical link/LIVE status were logged. The
archived legacy MIN-001 remains untouched. No perfume function or material
composition was inferred.

PBS-HOM-005 was published on 26 November after Sagar approved its hero and
dressing-area lifestyle image. The actual frame, side support, post, square base,
feet and visible base marks were retained; shop merchandise was removed from the
reflected setting. Fresh Shopify reads verified ACTIVE, Online Store publication
true, Point of Sale false, price ₹5,250, cost ₹3,850, one tracked piece, DENY
overselling, non-taxable/shippable, Mirrors taxonomy, only Home Decor collection
membership, Brown colour and no gift tags. Both media are READY with the hero
featured, and the canonical link/LIVE status were logged. All five Home Decor
submissions in this batch are complete. No size, magnification,
adjustment-range or hidden-storage claims were inferred.

PBS-HOM-004 was published on 26 November after Sagar approved its hero and
sideboard-display lifestyle image. Both preserve the red rim and seven rose
motifs. Fresh Shopify reads verified ACTIVE, Online Store publication true,
Point of Sale false, price ₹2,990, cost ₹2,250, one tracked piece, DENY overselling,
non-taxable/shippable, Decorative Plates taxonomy, only Home Decor collection
membership, plain colour references and no gift tags. Both media are READY with
the hero featured, and the canonical link/LIVE status were logged. No food-safety
or wall-mounting claims were inferred.

PBS-HOM-003 was published on 26 November after Sagar approved its hero and
console-table lifestyle image. An uncropped source established the complete
head outline before generation. Fresh Shopify reads verified ACTIVE, Online
Store publication true, Point of Sale false, price ₹1,999, cost ₹1,200, one tracked
piece, DENY overselling, non-taxable/shippable, Figurines taxonomy, only Home Decor
collection membership, plain colour references and no gift tags. Both media are
READY with the hero featured, and the canonical link/LIVE status were logged.
Shipping weight remains zero pending averages.

PBS-HOM-002 was published on 26 November with its approved hero and wider
TV-console lifestyle image. Sagar requested only these two views because no
back reference was available. Fresh Shopify reads verified ACTIVE, Online Store
publication true, Point of Sale false, price ₹2,850, cost ₹1,850, one tracked
piece, DENY overselling, non-taxable/shippable, Sculptures & Statues taxonomy,
only Home Decor collection membership, plain colour references and no gift tags.
Both media are READY with the hero featured. Its canonical link and LIVE status
were logged through the register helper.

PBS-HOM-001 was published on 26 November with approved front hero, back and
study-table lifestyle images. Sagar explicitly deferred the side view. Fresh
Shopify reads verified ACTIVE, Online Store publication true, Point of Sale
false, price ₹3,500, cost ₹2,500, one tracked piece, DENY overselling,
non-taxable/shippable, Figurines taxonomy, only Home Decor collection membership,
plain colour references and no gift tags. All three media are READY in the
approved order with the front hero featured. The LIVE register row and canonical
link were verified; weight remains zero pending actual category averages.
The current batch was frozen at HOM-001–005 and MIN-001–004; HOM-001–005 and MIN-001–002 are LIVE.

PBS-SAR-003's approved corrected hero, side and back views replaced its two
outdated gallery images on 26 November. Fresh Shopify reads verified all three
READY in that order, with the corrected hero featured and Online Store publication
true. Price ₹2,999, cost ₹1,999, stock one and the original publication time were
preserved. The old media were detached from this product, retaining the Files.
The saree prompts now explicitly map body/pallu/border/end-edge orientation,
preserve anatomical shoulder continuity across views, and check terminal fringe
placement against the specific source before generating derivative angles.

PBS-SAR-001's approved side and back worn views were added on 25 November.
Fresh Shopify reads verified all five media READY in this order: existing hero,
side, back, existing main detail, existing close detail. The hero remains featured;
the listing stays ACTIVE and published to Online Store, with SKU, ₹3,500 price,
₹2,500 cost and stock unchanged. The register row and original publication time
were preserved; only current gallery IDs/hashes were checkpointed. The add-products
skill now requires side/back views for new sarees at positions 2 and 3, with
consistent model/styling and source-grounded textile details.

PBS-SAR-002's approved side and back worn views were added on 25 November.
Fresh Shopify reads verified all four media READY in the order hero, side, back,
existing detail, with the hero featured. The listing remains ACTIVE and published
to Online Store; SKU, ₹4,999 price, ₹3,999 cost and stock were preserved. The
register's LIVE row and original publication time remain unchanged; current
gallery IDs/hashes were checkpointed. Exact approval and verification metadata
are retained in the ignored local correction folder.

## Current launch catalogue

The catalogue is being rebuilt with fresh standard SKUs after archiving the
legacy products. Completed listings so far:

- [PBS-HOM-001 — White Cat Figurine with Colourful Floral Motifs](https://periwinklebysherry.com/products/white-cat-figurine-with-colourful-floral-motifs), ₹3,500, approved front hero, back and study-table lifestyle images.
- [PBS-HOM-002 — Rustic Red Wooden House Ornament](https://periwinklebysherry.com/products/rustic-red-wooden-house-ornament), ₹2,850, approved hero and TV-console lifestyle image.
- [PBS-HOM-003 — Turquoise Wooden Giraffe Figurine](https://periwinklebysherry.com/products/turquoise-wooden-giraffe-figurine), ₹1,999, approved hero and console-table lifestyle image.
- [PBS-HOM-004 — Red-Rimmed Decorative Plate with Colourful Roses](https://periwinklebysherry.com/products/red-rimmed-decorative-plate-with-colourful-roses), ₹2,990, approved hero and sideboard-display lifestyle image.
- [PBS-HOM-005 — Dark Wooden Standing Mirror with Square Base](https://periwinklebysherry.com/products/dark-wooden-standing-mirror-with-square-base), ₹5,250, approved hero and dressing-area lifestyle image.
- [PBS-MIN-001 — Floral Handbag Miniature with Faceted Top](https://periwinklebysherry.com/products/floral-handbag-miniature-with-faceted-top), ₹2,100, approved hero and notebook lifestyle image with disclosed illustrative scale.
- [PBS-MIN-002 — Cobalt Blue Bottle Miniature with Gold-Toned Top](https://periwinklebysherry.com/products/cobalt-blue-bottle-miniature-with-gold-toned-top), ₹1,300, approved hero and notebook lifestyle image with disclosed illustrative scale.
- [PBS-MIN-003 — Blue Bird Miniature with Gold-Toned Details](https://periwinklebysherry.com/products/blue-bird-miniature-with-gold-toned-details), ₹1,250, approved hero and notebook lifestyle image with disclosed illustrative scale.
- [PBS-MIN-004 — Turquoise Rocking Horse Miniature with Heart Motifs](https://periwinklebysherry.com/products/turquoise-rocking-horse-miniature-with-heart-motifs), ₹1,350, approved hero and notebook lifestyle image with disclosed illustrative scale.
- [PBS-MIN-005 — Rabbit and Pram Miniature with Green Floral Base](https://periwinklebysherry.com/products/rabbit-and-pram-miniature-with-green-floral-base), ₹2,200, approved hero and notebook lifestyle image with disclosed illustrative scale.
- [PBS-MIN-006 — Pink Floral Dressing Table Miniature with Oval Mirror](https://periwinklebysherry.com/products/pink-floral-dressing-table-miniature-with-oval-mirror), ₹2,100, approved hero and notebook lifestyle image with disclosed illustrative scale; shipping weight 250 g.
- [PBS-MIN-008 — Red Cherry Miniature with Gold-Tone Stem and Leaf](https://periwinklebysherry.com/products/red-cherry-miniature-with-gold-tone-stem-and-leaf), ₹1,800, approved hero and notebook lifestyle image with disclosed illustrative scale; shipping weight 250 g.
- [PBS-MIN-009 — White Botanical Miniature Vase Set – Three Pieces](https://periwinklebysherry.com/products/white-botanical-miniature-vase-set-three-pieces), ₹650 for the three-piece set, approved hero and notebook lifestyle image with disclosed illustrative scale; shipping weight 250 g.
- [PBS-MIN-010 — Pale Blue Miniature Jug Pair](https://periwinklebysherry.com/products/pale-blue-miniature-jug-pair), ₹400 for the pair, approved hero and notebook lifestyle image with disclosed illustrative scale; shipping weight 250 g.
- [PBS-MIN-011 — Black Lidded Miniature Jar with Gold-Tone Pictorial Design](https://periwinklebysherry.com/products/black-lidded-miniature-jar-with-gold-tone-pictorial-design), ₹350, approved hero and notebook lifestyle image with disclosed illustrative scale; shipping weight 250 g.
- [PBS-MIN-012 — Burgundy Miniature Side Table with Curved Legs](https://periwinklebysherry.com/products/burgundy-miniature-side-table-with-curved-legs), ₹600, approved hero and notebook lifestyle image with disclosed illustrative scale; shipping weight 250 g.
- [PBS-MIN-013 — Brown Miniature Pedestal Desk with Gold-Tone Knobs](https://periwinklebysherry.com/products/brown-miniature-pedestal-desk-with-gold-tone-knobs), ₹950, approved hero and notebook lifestyle image with disclosed illustrative scale; shipping weight 250 g.
- [PBS-MIN-014 — White Miniature Display Cabinet with Gold-Tone Knobs](https://periwinklebysherry.com/products/white-miniature-display-cabinet-with-gold-tone-knobs), ₹2,100, approved hero and notebook lifestyle image with disclosed illustrative scale; shipping weight 250 g.
- [PBS-MIN-017 — Brown Miniature Rocking Chair with Spindle Back](https://periwinklebysherry.com/products/brown-miniature-rocking-chair-with-spindle-back), ₹925, approved hero and notebook lifestyle image with disclosed illustrative scale; shipping weight 250 g.
- [PBS-MIN-018 — Rustic Miniature House with Grey Tiled Roof](https://periwinklebysherry.com/products/rustic-miniature-house-with-grey-tiled-roof), ₹650, approved hero and notebook lifestyle image with disclosed illustrative scale; shipping weight 250 g.
- [PBS-MIN-020 — Red Typewriter-Shaped Decorative Miniature](https://periwinklebysherry.com/products/red-typewriter-shaped-decorative-miniature), ₹2,200, approved hero and notebook lifestyle image with disclosed illustrative scale; shipping weight 250 g.
- [PBS-MIN-021 — Cream Miniature Vase with Blue Fish Motif](https://periwinklebysherry.com/products/cream-miniature-vase-with-blue-fish-motif), ₹499, approved hero and notebook lifestyle image with disclosed illustrative scale; shipping weight 250 g.
- [PBS-MIN-022 — Cream Floral Cat Teapot Miniature](https://periwinklebysherry.com/products/cream-floral-cat-teapot-miniature), ₹625, approved hero and notebook lifestyle image with disclosed illustrative scale; shipping weight 250 g.
- [PBS-MIN-023 — Pale Blue Ornate Display Cabinet Miniature](https://periwinklebysherry.com/products/pale-blue-ornate-display-cabinet-miniature), ₹2,200, approved hero and notebook lifestyle image with disclosed illustrative scale; shipping weight 250 g.
- [PBS-MIN-024 — Brown Hutch Cabinet Miniature with Clear-Front Doors](https://periwinklebysherry.com/products/brown-hutch-cabinet-miniature-with-clear-front-doors), ₹1,658, approved hero and notebook lifestyle image with disclosed illustrative scale; shipping weight 250 g.
- [PBS-MIN-025 — Brown Tree-House Miniature with Turquoise Door](https://periwinklebysherry.com/products/brown-tree-house-miniature-with-turquoise-door), ₹1,550, approved hero and notebook lifestyle image with disclosed illustrative scale; shipping weight 250 g.
- [PBS-MIN-026 — Bridge and Pavilion Miniature Set of Three](https://periwinklebysherry.com/products/bridge-and-pavilion-miniature-set-of-three), ₹725 for one bridge and two pavilions, approved hero and notebook lifestyle image with disclosed illustrative scale; shipping weight 250 g.
- [PBS-MIN-027 — Blue and White Building Miniature Set of Seven](https://periwinklebysherry.com/products/blue-and-white-building-miniature-set-of-seven), ₹650 for all seven pieces, approved hero and notebook lifestyle image with disclosed illustrative scale; shipping weight 250 g.
- [PBS-MIN-028 — Vintage-Style Miniature Set of Four](https://periwinklebysherry.com/products/vintage-style-miniature-set-of-four), ₹550 for camera, fan, gramophone and lamp, approved hero and notebook lifestyle image with disclosed illustrative scale; shipping weight 250 g.
- [PBS-MIN-029 — Reddish-Brown Sideboard Miniature](https://periwinklebysherry.com/products/reddish-brown-sideboard-miniature), ₹2,600, approved hero and notebook lifestyle image with disclosed illustrative scale; shipping weight 250 g.
- [PBS-MIN-030 — Reddish-Brown Hutch Miniature with Crescent Details](https://periwinklebysherry.com/products/reddish-brown-hutch-miniature-with-crescent-details), ₹2,400, approved hero and notebook lifestyle image with disclosed illustrative scale; shipping weight 250 g.
- [PBS-SAR-001 — Lavender Saree with Pink Floral Motifs](https://periwinklebysherry.com/products/lavender-saree-with-pink-floral-motifs), ₹3,500, model hero, approved side and back views in positions 2/3, then two retained supporting details.
- [PBS-SAR-002 — Teal Saree with Geometric Leaf Motifs](https://periwinklebysherry.com/products/teal-saree-with-geometric-leaf-motifs), ₹4,999, model hero, approved side and back views in positions 2/3, then the retained supporting detail.
- [PBS-SAR-003 — Teal Blue Saree with Pink Striped Pallu](https://periwinklebysherry.com/products/teal-blue-saree-with-pink-striped-pallu), ₹2,999, corrected pallu hero followed by approved side and back views.
- [PBS-SAR-004 — Yellow Saree with Taupe Geometric Pallu](https://periwinklebysherry.com/products/yellow-saree-with-taupe-geometric-pallu), ₹12,500; DRAFT hold for refined images since 29 November.
- [PBS-SAR-005 — Plum Checked Saree with Teal Patterned Pallu](https://periwinklebysherry.com/products/plum-checked-saree-with-teal-patterned-pallu), ₹11,500; DRAFT hold for refined images since 29 November.
- [PBS-SKZ-001 — Black Unstitched Salwar Suit with Colourful Geometric Motifs](https://periwinklebysherry.com/products/black-unstitched-salwar-suit-with-colourful-geometric-motifs), ₹7,850.
- [PBS-SKZ-002 — Navy Pictorial Motif Unstitched Salwar Suit with Red Dupatta](https://periwinklebysherry.com/products/navy-pictorial-motif-unstitched-salwar-suit-with-red-dupatta), ₹5,250, finished salwar kameez visualization and worn detail; supplied unstitched.
- [PBS-SKZ-003 — Pale Grey Floral Motif Unstitched Salwar Suit](https://periwinklebysherry.com/products/pale-grey-floral-motif-unstitched-salwar-suit), ₹4,999, approved standing and seated worn styling visualizations; supplied unstitched.
- [PBS-SKZ-004 — Cream Geometric Neckline Unstitched Salwar Suit with Striped Dupatta](https://periwinklebysherry.com/products/cream-geometric-neckline-unstitched-salwar-suit-with-striped-dupatta), ₹7,800, approved standing and seated worn styling visualizations; supplied unstitched.
- [PBS-SKZ-005 — Pink Bird Motif Unstitched Salwar Suit](https://periwinklebysherry.com/products/pink-bird-motif-unstitched-salwar-suit), ₹3,750, approved standing and seated worn styling visualizations; supplied unstitched.
- [PBS-DUP-001 — White Dupatta with Green Motifs and Geometric Border](https://periwinklebysherry.com/products/white-dupatta-with-green-motifs-and-geometric-border), ₹5,999, approved standing hero and seated supporting pose.
- [PBS-DUP-002 — Turquoise Dupatta with Silver-Toned Paisley Border](https://periwinklebysherry.com/products/turquoise-dupatta-with-silver-toned-paisley-border), ₹3,999, standing hero and complementary seated shoulder-drape view.
- [PBS-DUP-003 — Burgundy Dupatta with Cream Geometric Motifs](https://periwinklebysherry.com/products/burgundy-dupatta-with-cream-geometric-motifs), ₹4,999, approved standing hero and seated supporting pose.
- [PBS-DUP-004 — Blue-Grey Dupatta with Colourful Birds and Tree Motif](https://periwinklebysherry.com/products/blue-grey-dupatta-with-colourful-birds-and-tree-motif), ₹6,500, approved standing hero and seated supporting pose.
- [PBS-DUP-005 — Charcoal Grey Dupatta with Pink Geometric Border](https://periwinklebysherry.com/products/charcoal-grey-dupatta-with-pink-geometric-border), ₹3,500, approved standing hero and seated supporting pose.
- [PBS-JEW-001 — Teal Green Leaf Drop Earrings](https://periwinklebysherry.com/products/teal-green-leaf-drop-earrings), ₹450 per pair, approved Indian-model face close-up and product-only tabletop view.
- [PBS-JEW-002 — Teal Floral Round Drop Earrings](https://periwinklebysherry.com/products/teal-floral-round-drop-earrings), ₹440 per pair, approved Indian-model face close-up and product-only tabletop view.
- [PBS-JEW-003 — Copper-Tone Rectangular Beaded Drop Earrings](https://periwinklebysherry.com/products/copper-tone-rectangular-beaded-drop-earrings), ₹545 per pair, approved Indian-model face close-up and product-only tabletop view.
- [PBS-JEW-004 — Yellow and Purple Silver-Tone Disc Drop Earrings](https://periwinklebysherry.com/products/yellow-and-purple-silver-tone-disc-drop-earrings), ₹520 per pair, approved Indian-model face close-up and product-only tabletop view.
- [PBS-JEW-005 — Blue Tulip Rectangular Drop Earrings](https://periwinklebysherry.com/products/blue-tulip-rectangular-drop-earrings), ₹480 per pair, approved Indian-model face close-up and product-only tabletop view.

Each completed listing was verified ACTIVE and published to the Online Store,
with one tracked piece, overselling disabled and its appropriate category
collection. Register rows are LIVE with canonical links and publication times.
The 24 November four-product audit verified unique titles/SKUs/descriptions,
populated types, no gifts, and model heroes first with a supporting detail each.
The resumed fourteen-product batch is complete: SKZ-002–005, DUP-001–005 and
JEW-001–005 are LIVE with approved images and canonical register links. Sagar
confirmed on 25 November that SKZ-003–005 photo linking had finished, allowing
those previously skipped products to be completed. SKZ-003's partly visible
blue fabric was confirmed to belong to another product and was excluded.
The final helper read returned an empty product queue, no pending transactions,
no pending stock requests and no register problems. No drafts or blocked rows
remain in this batch. See
[the earlier batch audit](product-operations/test-report.md#four-product-batch--24-november-2026).

SKZ-005 was published on 25 November after Sagar approved both unchanged final
images. Fresh reads verified ACTIVE, Online Store publication true, Point of Sale
false, price ₹3,750, cost ₹2,000, one tracked piece, overselling disabled,
non-taxable/shippable, Salwar Kameez & Suit Sets taxonomy, Unstitched Salwar Suit
type, Pink/Black colour references, only Salwar Suit Sets collection membership
and no gift tags. Both media are READY with the standing finished salwar kameez
visualization featured and a distinct seated worn view second. Both retain the
dark bird motifs and leafy hem border; no dupatta was inferred. The description
states supplied unstitched and distinguishes illustrative tailoring and plain
styling trousers/footwear. Its LIVE register entry was verified. No existing SKU
match was found. The final catalogue audit found twenty ACTIVE products with
unique titles/descriptions/SKUs, no blank SKUs and all types populated. All twenty
retain zero shipping weights pending actual category averages. Physical label
printing and attachment remain client actions; no actual print is asserted.

SKZ-004 was published on 25 November after Sagar approved both unchanged final
images. Fresh reads verified ACTIVE, Online Store publication true, Point of Sale
false, price ₹7,800, cost ₹5,800, one tracked piece, overselling disabled,
non-taxable/shippable, Salwar Kameez & Suit Sets taxonomy, Unstitched Salwar Suit
type, Cream/Yellow/Red/Green colour references, only Salwar Suit Sets collection
membership and no gift tags. Both media are READY with the standing finished
salwar kameez visualization featured and distinct seated worn view second.
The description states supplied unstitched and distinguishes illustrative
tailoring and plain styling trousers/footwear. The geometric front and source
dupatta stripe/check/tassel details remain visible. Its LIVE register entry was
verified. No existing SKU match was found. The fresh catalogue audit found
nineteen ACTIVE products with unique titles/descriptions/SKUs, no blank SKUs and
all types populated. All nineteen retain zero shipping weights pending actual
category averages.

SKZ-003 was published on 25 November after Sagar approved both unchanged final
images. Fresh reads verified ACTIVE, Online Store publication true, Point of Sale
false, price ₹4,999, cost ₹2,000, one tracked piece, overselling disabled,
non-taxable/shippable, Salwar Kameez & Suit Sets taxonomy, Unstitched Salwar Suit
type, Grey/Red/Yellow/Green colour references, only Salwar Suit Sets collection
membership and no gift tags. Both media are READY with the standing finished
salwar kameez visualization featured and distinct seated worn view second.
The description states supplied unstitched and identifies tailoring, plain
trousers and footwear as illustration/styling. The unrelated blue fabric was
excluded. Its LIVE register entry was verified. No existing SKU match was found.
The fresh catalogue audit found eighteen ACTIVE products with unique
titles/descriptions/SKUs, no blank SKUs and all types populated. All eighteen
retain zero shipping weights pending actual category averages.

JEW-005 was published on 25 November after Sagar approved both unchanged final
images. Fresh reads verified ACTIVE, Online Store publication true, Point of
Sale false, price ₹480 per pair, cost ₹320, one tracked pair, overselling disabled,
non-taxable/shippable, Earrings taxonomy, European earrings product type,
Blue/White/Green/Silver colour references, only Jewellery collection membership
and no gift tags. Both media are READY with the Indian model face close-up
featured and product-only tabletop second. Its LIVE register entry was verified.
The archived legacy exact SKU match remains untouched under the authorised
rebuild. The final catalogue audit found seventeen ACTIVE products with unique
titles/descriptions/SKUs, no blank SKUs and all types populated. All seventeen
retain zero shipping weights pending actual category averages. Physical label
printing and attachment remain client actions; no actual print is asserted.

JEW-004 was published on 25 November after Sagar approved both unchanged final
images. Fresh reads verified ACTIVE, Online Store publication true, Point of
Sale false, price ₹520 per pair, cost ₹380, one tracked pair, overselling disabled,
non-taxable/shippable, Earrings taxonomy, European earrings product type,
Silver/Yellow/Purple colour references, only Jewellery collection membership and
no gift tags. Both media are READY with the Indian model face close-up featured
and product-only tabletop second, preserving the pair's reversed yellow/purple
accents. Its LIVE register entry was verified. No existing SKU match was found.
The fresh catalogue audit found sixteen ACTIVE products with unique
titles/descriptions/SKUs, no blank SKUs and all types populated. All sixteen
retain zero shipping weights pending actual category averages.

JEW-003 was published after Sagar approved both unchanged final images. Fresh
reads verified ACTIVE, Online Store publication true, Point of Sale false,
price ₹545 per pair, cost ₹380, one tracked pair, overselling disabled,
non-taxable/shippable, Earrings taxonomy, European earrings product type,
Bronze/Red/Turquoise blue colour references, only Jewellery collection membership
and no gift tags. Both media are READY, with the Indian model face close-up
featured and product-only tabletop second. Its LIVE register entry was verified.
The archived loose SKU-search result remains untouched. The fresh catalogue
audit found fifteen ACTIVE products with unique titles/descriptions/SKUs, no
blank SKUs and all types populated. All fifteen retain zero shipping weights
pending actual category averages.

JEW-002 was published after Sagar approved both unchanged final images. Fresh
reads verified ACTIVE, Online Store publication true, Point of Sale false,
price ₹440 per pair, cost ₹220, one tracked pair, overselling disabled, Teal
colour, Earrings taxonomy, European earrings product type and only Jewellery
collection membership. Both media are READY with the face close-up featured
and product-only tabletop second. Its LIVE register entry was verified. The
archived loose SKU-search result was left untouched. The fresh catalogue audit
found fourteen ACTIVE products with unique titles/descriptions/SKUs, no blank
SKUs and all types populated. All fourteen retain zero shipping weights pending
actual category averages.

JEW-001 was published after Sagar approved both unchanged final images. Fresh
reads verified ACTIVE, Online Store publication true, Point of Sale false,
price ₹450 per pair, cost ₹250, one tracked pair, overselling disabled, Teal
colour, Earrings taxonomy, European earrings product type and only Jewellery
collection membership. Both media are READY with the face close-up featured
and product-only tabletop second. Its LIVE register entry was verified. The
archived legacy search result with a differently formatted SKU was left untouched.
The fresh catalogue audit found thirteen ACTIVE products with unique titles,
descriptions and SKUs, no blank SKUs and all types populated. All thirteen retain
zero shipping weights pending actual category averages.

DUP-004 was published after Sagar approved both unchanged final images. Fresh
reads verified ACTIVE, Online Store publication true, Point of Sale false,
price ₹6,500, cost ₹5,000, one tracked piece, overselling disabled, Grey/Multicolor
colours, Dupattas taxonomy, only Dupattas collection membership, no gift tags,
and two READY images with the approved standing hero featured. Its LIVE
register entry was verified. The fresh catalogue audit found twelve ACTIVE
products with unique titles/descriptions/SKUs, no blank SKUs and all types
populated. All twelve retain zero shipping weights pending category averages.

DUP-005 was published after Sagar approved both unchanged final images. Fresh
reads verified ACTIVE, Online Store publication true, Point of Sale false,
price ₹3,500, cost ₹2,250, one tracked piece, overselling disabled, Grey/Pink
colours, Dupattas taxonomy, only Dupattas collection membership, no gift tags,
and two READY images with the approved standing hero featured. Its LIVE
register entry was verified. The fresh catalogue audit found eleven ACTIVE
products with unique titles/descriptions/SKUs, no blank SKUs and all types
populated. All eleven retain zero shipping weights pending category averages.

DUP-003 was published after Sagar approved both unchanged final images. Fresh
reads verified ACTIVE, Online Store publication true, Point of Sale false,
price ₹4,999, cost ₹3,500, one tracked piece, overselling disabled, Red/Cream
colours, Dupattas taxonomy, only Dupattas collection membership, no gift tags,
and two READY images with the approved standing hero featured. Its LIVE
register entry was verified. The fresh catalogue audit found ten ACTIVE products
with unique titles/descriptions/SKUs, no blank SKUs and all types populated.
All ten retain zero shipping weights pending actual category averages.

DUP-001 was published after Sagar explicitly approved the unchanged final hero
and seated view. Fresh Shopify reads verified ACTIVE, Online Store publication
true, Point of Sale false, price ₹5,999, cost ₹4,250, one tracked piece,
overselling disabled, White/Green colours, Dupattas taxonomy and only the
Dupattas collection. Both images are READY with the approved hero featured.
Its LIVE register entry was verified. The fresh catalogue audit found nine
ACTIVE products with unique titles/descriptions/SKUs, no blank SKUs and all
product types populated. All nine retain zero shipping weights pending actual
category averages.

The fresh audit after publishing DUP-002 found eight ACTIVE products, unique
titles/descriptions/SKUs, no blank SKUs and all product types set. All eight still
have zero shipping weights pending category averages. DUP-002 was verified with
cost ₹2,999, price ₹3,999, one tracked piece, overselling disabled, two READY
images with the standing hero featured, Dupattas taxonomy, Teal colour reference
and only the Periwinkle Dupattas collection. It has no gift tags or memberships,
is published to Online Store only, and its LIVE register entry was verified.

The interim audit after publishing PBS-SKZ-002 found seven ACTIVE products with
unique titles, descriptions and SKUs, no blank SKUs, and all product types set.
All seven retain zero shipping weights pending category averages. SKZ-002 has
one tracked piece, cost ₹3,850, price ₹5,250, overselling disabled, two READY
images with the approved hero featured, correct Salwar Kameez taxonomy and suit
collection, and no gift tags or collections. Online Store publication is true;
Point of Sale publication is false. Its LIVE register entry was verified.

Jewellery imagery now follows Sagar's specific rule: a close-up of an Indian
model's face wearing the actual piece as hero, then a product-only photograph
on a restrained aesthetic table. The skill and linked references were updated
and validated. This replaces a second model pose for jewellery only.

Sagar clarified the standing apparel imagery rule: every gallery image must
show a model wearing the finished product. Supporting images must add a
complementary pose or drape rather than merely zooming or cropping the hero,
as clarified while processing DUP-002. From DUP-001 onward, prepare and audit
the draft, then show the complete final image set and obtain one explicit user
confirmation before activation/publication. Store the decision against the exact
ordered image hashes; unchanged approved images need no second prompt.
Never use fabric presentations, flat lays or models holding uncut cloth. For
unstitched sets, disclose that the tailored look is illustrative. The skill and
its linked listing/image references now follow this rule. Existing LIVE gallery
changes are outside this intake batch and have not been applied retroactively.

New product processing does not classify any category or price as a gift.
A [separate gifting automation](product-operations/improvements.md#deferred-gifting-automation)
is deferred. The skill now includes category-specific editorial prompts and
the verified API fast path from the first live run. Shipping weights still
follow the existing zero-weight convention pending actual category averages.

The older SKU/stock/collection counts below describe their dated legacy audits,
not the active launch catalogue after this rebuild.

## Open items

The [29 November launch audit](launch-audit.md) is the current checklist and
contains the storefront test evidence and live order/return steps.

### Blocking launch

- [ ] Finish the client's product review, then remove the review box and delete
      the **Product review** blog. Follow [product-review.md](product-review.md#remove-it-before-launch).
- [x] PR #33 merged; MAIN theme settings/code and mobile rendering verified.
- [ ] Client completes policy identity/address/GST/support-hour details.
      Sagar explicitly deferred these on 29 November while they are arranged.
- [x] All Home Decor individual weights saved and verified: HOM-001/005
      1,000 g each, HOM-002 850 g, HOM-003 750 g and HOM-004 1,000 g.
      Packed parcel weights/dimensions still require checking before courier booking.
- [x] Razorpay live sale and refund verified on PBS1003: both ₹1,499 SUCCESS,
      test:false. Shopify REFUNDED; merchant settlement remains unverified.
- [x] Sender-domain Authenticated in Shopify; previous Unverified warning gone.
- [x] Shiprocket dashboard accessible after Sagar login; Shopify channel is
      Connected/enabled, correct store URL, fetch-all-unfulfilled selected.
- [x] Sagar confirmed Bengaluru 560066 as dispatch origin on 30 November.
- [x] Sagar saved/verified “Periwinkle Bengaluru Warehouse”. Fresh UI confirms
      VERIFIED, active, Pickup Available and PRIMARY after the primary update.
      Cuttack retained as secondary; Shopify origin needs no change.
- [x] Shiprocket Aadhaar KYC verified per Sagar's 10 December check in the
      client's owner account. Separate operations account lacks KYC access;
      this explains the earlier conflicting screen.
- [x] PBS1003 real order imported to Shiprocket with prepaid ₹1,499 and Bengaluru
      pickup; delayed appearance after initial sync. No AWB assigned.
- [x] With explicit approval, cancelled refunded PBS1003 only in Shiprocket;
      CANCELED verified. Shopify refund/quantity preserved.
- [ ] Verify destination serviceability, packed weight/dimensions and actual
      tracking/delivery during the separate shipping test.
- [x] PBS1003 confirmation email sent in Shopify; Sagar confirmed inbox receipt.
- [x] Sagar received refund-initiation emails from both Shopify and Razorpay.
- [ ] Verify tracking notification receipt during actual shipping.
- [ ] Review Shopify Billing's India address-format warning. Saved payment
      method is present and displayed past bills are paid.
- [x] Sagar placed PBS1003 for MIN-003; live payment/email/stock decrease passed.
- [x] Full original-payment ₹1,499 REFUND SUCCESS; stock restored once to 1.
- [ ] Buyer confirms ₹1,499 credited back to the original payment account.
- [ ] Run actual shipping, return and store-credit redemption on a separate order.
- [ ] Remove the storefront password only at the approved public launch.

### On hold and follow-up

- SAR-004/005 stay drafts until image refinement and explicit republication.
- Gifting and Readymades are deferred. Empty material/craft/Heirloom links are
  hidden in the launch theme; Coming Soon remains enabled by Sagar's request.
- Test form/newsletter receipt with an authorised message and confirm external
  social/Substack destinations. No messages were sent during the audit.
- Confirm the journal's “Milano glass” claim with the client.
- Discard dummy SKU labels/test posts and confirm physical label printing.
- Client shortcut weight input/correction, register and CSV/Numbers weight
  fields, and copied-caption weight are explicitly deferred until after launch.
- Legacy catalogue clean-up is recorded in the
  [superseded checklist](archive/launch-checklist-before-2026-11-29.md). It must
  not be mistaken for defects in the new 28-product launch set.

### Test order

Sagar placed/paid PBS1003 on 30 November for PBS-MIN-003, Blue Bird Miniature with
Gold-Toned Details: ₹1,250 + ₹249 shipping = ₹1,499. Live payment, confirmation
inbox receipt and stock cycle 1 → 0 → 1 are verified. Full original-payment
₹1,499 refund is SUCCESS in Shopify; Sagar received Shopify/Razorpay initiation
emails. Buyer payment-account credit remains pending. Shiprocket import passed;
its unshipped test entry was cancelled with explicit approval, no AWB assigned.
No courier was booked. The item is 250 g. Follow the
[full order and return checklist](launch-audit.md#live-order-and-return-checklist).
An ordinary approved return yields item-value store credit; a cash-refund test
is a separate eligible action. Do not count a cancellation as a completed return.

## How the store is set up

### Catalogue

28 active, Online Store-published launch products: three Sarees and five each
of Salwar Kameez, Dupattas, Jewellery, Home Decor and Miniatures. SAR-004/005
are drafts. The new launch set has unique canonical SKUs, descriptions and
tracked inventory that stops selling at zero. Legacy products are outside
this set; the old 501-product snapshot is superseded.

### Collections

Counts below are active launch products, not historical collection totals.

| Collection | Handle | Active launch products |
|---|---|---|
| Sarees | `periwinkle-sarees` | 3 |
| Salwar Kameez | `periwinkle-salwar-suit-sets` | 5 |
| Dupattas & Stoles | `frontpage` | 5 |
| Jewellery | `periwinkle-jewellery-india-hasn-t-seen-yet` | 5 |
| Miniatures | `periwinkle-miniatures` | 5 |
| Home Decor | `periwinkle-ceramics` | 5 |

No active launch products belong to the material miniatures collections,
The Block Print Edit, Benaras, Heirloom, Couture, Accessories or Gifting.
These collections were retained, not deleted or retagged.

### Menus

PR #33 selects staged `launch-main-menu` and `launch-footer-shop`. Both contain
Miniatures · Sarees · Salwar Kameez · Dupattas & Stoles · Jewellery · Home Decor.
Header and mobile drawer use the same menu. Gifting/Readymades/empty Heirloom
are absent. Existing `main-menu`/`footer-shop` were preserved; the live theme
used them until PR #33 merged; fresh MAIN theme reads verified the launch
menu handles deployed. The collections directory is also curated to
these six categories.

- **Footer — Help:** Shipping & Delivery · Returns & Refunds · Privacy Policy ·
  Terms of Service.
- **Footer — Explore:** Our Story · Blogs · Contact Us · Community.

### Shipping

One domestic India profile, shipped from "Shop location". Its Villa #6 / Palm
Meadows Extension / Bengaluru 560066 address is populated (verified 29 Nov).
Six active rates and no locations without rates. All five Home Decor items now
have individual weights; HOM-001/005 were set to 1,000 g each on 2 December. Courier packed-weight/dimension
checks remain separate from these Shopify product weights.

| Zone | Order weight | Rate |
|---|---|---|
| Domestic (India) | 0–0.5 kg | ₹249 |
| | 0.5–1 kg | ₹299 |
| | 1–1.5 kg | ₹349 |
| | 1.5–2 kg | ₹399 |
| | 2–3 kg | ₹449 |
| | over 3 kg | ₹499 |

### Discounts

- **Free shipping on orders of ₹10,000 and above:** automatic, active since
  24 October 2026. It combines with product and order discounts.

### Payments, fulfilment and accounts

- **Payments:** Razorpay, prepaid only, no cash on delivery. Active with test
  mode OFF, saved/rechecked in Admin on 29 November; capture is automatic.
  PBS1003 passed the live payment check on 30 November; settlement and refund
  receipt remain unverified.
- **Fulfilment:** Shiprocket channel 12013246, Periwinkle By Sherry, is
  Connected/enabled to https://muzmvk-t1.myshopify.com. Fetch all unfulfilled
  orders is selected. Last order sync shown 30 Nov, 09:06 AM; inventory Never
  Synced. Delivery mapping includes Picked Up/Shipped/In Transit → In Transit,
  Out For Delivery → Out For Delivery and Delivered → Delivered. No settings
  changed. Wallet displays ₹500. Bengaluru 560066 is the confirmed dispatch
  location. Sagar saved/verified “Periwinkle Bengaluru Warehouse”; its list row
  shows VERIFIED, active and Pickup Available. Primary selection was updated
  successfully and its PRIMARY badge verified. Cuttack is retained as secondary.
  Sagar confirmed Aadhaar KYC in the client's owner account on 10 December;
  the operations account has restricted KYC access. Real import passed on
  PBS1003. Destination serviceability, courier booking and actual shipping
  remain untested. Checkout rates come
  from Shopify, not Shiprocket.
- **Customer accounts:** the newer customer accounts, with guest checkout
  allowed. This supports store credit, which change-of-mind returns are
  refunded as under the refund policy.
- **Taxes:** prices include GST, and shipping is not taxed.

### Contact details

Use these everywhere customers see them:

| Detail | Value |
|---|---|
| Email | support@periwinklebysherry.com |
| Phone / WhatsApp | +91 99726 95620 |
| Returns address | Saveri Mohanty, Villa #6, Palm Meadows Extension, Adarsh Palm Meadows, Ramagodanahalli, Varthur Main Road, Whitefield, Bengaluru 560066 |
| Grievance Officer | Saveri Mohanty |

The theme shows them in the footer, the mobile menu drawer, the Contact page
and the community page.
