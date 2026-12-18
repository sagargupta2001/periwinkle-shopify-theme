# Client product correction checklist

Updated 17 December 2026. The 10 December assessment recorded 13 miniature
holds and 56 saree holds. The saree reset below leaves three current saree holds.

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

## Sarees — 3 current holds

| SKU / scope | Issue | Action needed |
|---|---|---|
| PBS-SAR-004 — yellow with taupe geometric pallu | Generated images were incorrect; existing listing is held as a Shopify draft. | Confirm the correct complete source gallery; operator regenerates faithful images, obtains final approval and republishes the existing listing. |
| PBS-SAR-005 — plum checks with teal patterned pallu | Generated images were incorrect; existing listing is held as a Shopify draft. | Confirm the correct complete source gallery; operator regenerates faithful images, obtains final approval and republishes the existing listing. |
| PBS-SAR-009 | Source photos missing from album. | Supply usable original photos confirmed against the physical saree and SKU. |

### Saree re-registration — 17 December 2026

The owner approved archiving 53 blocked submissions after PBS-SAR-010 because
some album photos had duplicate or mismatched product identities. The archive
retains the original submission identity, status, agent block, and available
legacy links and activity. The shared archive is at
`migration/saree-reregistration-20261217`, with a verified local backup under
`product-ops/local/backups/saree-reregistration-20261217`.

The next suggested SKU is **PBS-SAR-011** and **New Product → Saree** is enabled.
Remove any old physical labels from **PBS-SAR-011 through PBS-SAR-066** before
re-registering those pieces. This includes PBS-SAR-016, PBS-SAR-023, and
PBS-SAR-054, which were previously assigned and cancelled. Register one physical
saree at a time with fresh photos of that piece. A reused SKU identifies the
new submission by its new submission date and time.

## How to provide corrections

For individual fixes, use the same SKU in **View or manage product photos →
Manage product photos** in the installed shortcut, saving originals to the shared
**Periwinkle Operations** gallery. Verify the physical SKU label before linking
photos; show each included piece clearly with nothing cropped or obscured.
Several photos may belong to one SKU when they show the same sold product or set.
Report which SKU was corrected so its block can be reviewed and explicitly
released. A new photo alone does not automatically publish or clear a block.
