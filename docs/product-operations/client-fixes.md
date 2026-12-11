# Client product correction checklist

Updated: 11 December 2026. The hold assessment below is the 10 December
snapshot: **69 products on hold: 13 miniatures and 56 sarees**, with 80 LIVE and
149 total records at that time. Later SKZ imagery work preserves these holds;
the latest visual Register snapshot contains 165 rows.

## SKZ pants imagery correction — 11 December 2026

**Complete:** all SKZ-001–005 galleries were individually approved and applied.
Final batch audit verified five READY images in order, correct featured hero and
matching durable iCloud cover for every product; original sources/history retained.
Visual Register refreshed. No SKZ products remain pending in this correction batch.

Each gallery uses straight-cut ankle-length pants and five views: hero, side,
back, complementary front and seated. All items remain unstitched; plain pants
and footwear are styling. Where rear design is not evidenced, back views are
plain tailoring visualizations with no invented decoration. SKZ-003/005 copy
makes that limitation explicit. SKZ-005's final v3 removes the unsupported tonal
fabric decoration from earlier candidates. The reusable SKZ prompt includes these
rules and guards against propagating invented texture.

Private evidence is retained under each SKU's `product-ops/local/processing/`
working directory: exact prompts, ordered approved image hashes, final Shopify
query and durable-gallery receipt. The cross-product verification is
`product-ops/local/skz-pants-batch-final-audit.json`. Old generated assets and
source/history are retained; prices, stock, status and handles were unchanged.
New SKZ intake is separate from this completed correction.

## Miniatures — 13 products

| SKU | Issue | Action needed |
|---|---|---|
| PBS-MIN-007 | Album photo duplicates MIN-006. | Match the physical item and SKU label; supply the correct gallery for MIN-007. |
| PBS-MIN-015 | Album photo duplicates MIN-013. | Match the physical item and SKU label; supply the correct gallery for MIN-015. |
| PBS-MIN-016 | Source photo missing. | Supply usable original photos confirmed for this SKU. |
| PBS-MIN-019 | Source photo missing from album. | Supply usable original photos confirmed for this SKU. |
| PBS-MIN-036 | Source photo missing from album. | Supply usable original photos confirmed for this SKU. |
| PBS-MIN-039 | Display cabinet's upper crest is cropped. | Photograph the complete cabinet, with space above the highest ornament and the entire base visible. |
| PBS-MIN-046 | Haunted house is blurred; packaging hides part of its right side. | Supply a sharp, unobstructed photo of the complete house and base. |
| PBS-MIN-049 | Source photo missing from album. | Supply usable original photos confirmed for this SKU. |
| PBS-MIN-051 | Floral upholstered seat with attached table: highest central crest remains cropped, including in the supplied crop. | Photograph the complete seat and table with space above the crest and all feet visible. |
| PBS-MIN-054 | Several birds are blurred and some are partly cropped; sold contents are unclear. | Confirm exactly which bird(s) ₹599 includes and provide sharp photos showing every included piece completely. |
| PBS-MIN-059 | Six different gold-tone/dark miniatures appear together; sold contents are unclear. | Confirm whether ₹1,050 includes all six or identify exactly which piece(s) it includes. |
| PBS-MIN-061 | Four-vase set is too blurred to preserve patterns and rims. | Supply a sharper complete photo. **All four vases at ₹450 are already confirmed; no further contents confirmation is needed.** |
| PBS-MIN-066 | Round lidded bowl's floral openwork, knob and side details are blurred. | Supply a sharp full-product photo showing the entire lid and bowl. |

## Sarees — 56 products

| SKU / scope | Issue | Action needed |
|---|---|---|
| PBS-SAR-004 — yellow with taupe geometric pallu | Generated images were incorrect; existing listing is held as a Shopify draft. | Confirm the correct complete source gallery; operator regenerates faithful images, obtains final approval and republishes the existing listing. |
| PBS-SAR-005 — plum checks with teal patterned pallu | Generated images were incorrect; existing listing is held as a Shopify draft. | Confirm the correct complete source gallery; operator regenerates faithful images, obtains final approval and republishes the existing listing. |
| PBS-SAR-009 | Source photos missing from album. | Supply usable original photos confirmed against the physical saree and SKU. |
| Every existing saree after PBS-SAR-010 — 53 records | User requested a blanket block because of duplicate/mismatched album identities. SAR-011 specifically has two visually distinct design groups under one album SKU. | Pause processing until the client discussion decides between re-registering verified remaining pieces starting at SAR-011 and repairing each existing SKU/gallery individually. |

The 53 existing records are **SAR-011–015, SAR-017–022, SAR-024–053 and
SAR-055–066**, all with the PBS- prefix. SAR-016, SAR-023 and SAR-054 have no
current Register records; no missing-number records were created. This blanket
block also applies to processing later sarees until explicitly released.

**Pending decision, not an approved reset:** keep SAR-010 and earlier records
intact. Do not delete or renumber submissions, reset the SKU counter, reuse
labels, replace galleries or create replacement records until the approach is
explicitly agreed. If re-registration is chosen, first plan a backed-up archive
and old-to-new SKU mapping so existing references and history remain traceable.

## How to provide corrections

For individual fixes, use the same SKU in **View or manage product photos →
Manage product photos** in the installed shortcut, saving originals to the shared
**Periwinkle Operations** gallery. Verify the physical SKU label before linking
photos; show each included piece clearly with nothing cropped or obscured.
Several photos may belong to one SKU when they show the same sold product or set.
Report which SKU was corrected so its block can be reviewed and explicitly
released. A new photo alone does not automatically publish or clear a block.

For the saree group after SAR-010, wait for the numbering/reconciliation decision
before doing individual fixes or creating replacement submissions.
