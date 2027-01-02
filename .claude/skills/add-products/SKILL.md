---
name: add-products
description: Process Periwinkle products one at a time from verified Drive galleries through image approval, Shopify publication and Register cover linking. Also corrects a named product's price, weight or material and handles the client's stock requests. Status is read-only; skill maintenance never starts a batch.
---

# Create Periwinkle products

Use the shared **Periwinkle Operations** root resolved by
`product-ops/local/operations-root.json`. The old root is retired. Fetch original
galleries directly from Drive; ask for source help only when missing, unusable or
unverified. Shared Albums and Mac Photos are legacy fallbacks.

## Scope

### Image confirmation is disabled until the store owner re-enables it

The store owner delegated the image decision to the agent for authorized
product processing. After inspecting the complete gallery and passing all
source, visual QA and Shopify draft checks, proceed directly from READY to
publication. Skip the separate image confirmation, the approval handoff refresh
and the waiting checkpoint in steps 4–5. Record the agent's approval for the
exact ordered image hashes with `approval.scope: agent_qa_under_standing_authorization`,
the store owner's actual instruction in `approval.wording`, the agent as reviewer
in `approval.source`, and the review time in `approval.recordedAt`. If QA fails or
item facts conflict, follow the correction or block workflow. Verify LIVE and
refresh the visual Register as usual. Use the confirmation procedure in step 5
again only when the store owner explicitly re-enables it.

- `process` / this skill: freeze the eligible queue, work one SKU at a time,
  prepare its complete audited draft, complete the active image review procedure,
  publish/verify/log LIVE, link its approved cover, then advance.
- `process SKU`: that SKU only. `list SKU`: prepare DRAFT/READY, then stop.
  `live SKU`: publish its prepared listing after the active review procedure
  is complete for the exact images.
- `status`: read Register and relevant Shopify state; no claims or repairs.
- `review`: read the client's storefront review comments, propose corrections to
  live products and apply only the approved ones. Follow
  [review corrections](references/review-corrections.md). Starts no new listings.
- `correct SKU` or `stock`: fix a named product's price, weight or material, or handle
  the client's stock requests. Follow [corrections and stock](references/corrections-and-stock.md).
  Starts no new listings.
- Skill/efficiency/documentation requests never authorize real product processing.
- Existing blocked jobs and manual holds stay blocked until explicit resolution.
  The [saree correction checklist](../../../docs/product-operations/client-fixes.md)
  records the three current holds. For reused saree SKUs from PBS-SAR-011 onward,
  bind processing to the new submission and its verified source gallery.
- Leave unrelated LIVE products, stock requests, store/theme settings and archived
  products alone. No gift tags/collections or workflow tags. Do not reset or
  renumber records. A named live correction authorizes that correction only.

## Load context once, then resume narrowly

Use [low-usage execution](references/low-usage.md) for helper commands and compact
tool output. Read [listing rules](references/shopify-listing.md) and
[API fast path](references/shopify-fast-path.md) once per fresh processing session.
Read only the current category's section of
[imagery](references/product-imagery.md). Do not reread these on every SKU or
approval reply if available in context. If instructions were supplied in the
message, do not fetch another copy. The .agents path is a symlink to .claude.

Load other references **only when needed**:
[Register commands/receipts](references/register-helper.md) for unfamiliar writes or recovery;
[listing checklist](../../../docs/product-operations/listing-checklist.md) for an unresolved listing rule;
[operations overview](../../../docs/product-operations/agent-processing.md) for setup questions;
[colours](references/colours.md) for any row with a `colour`, before its first Shopify write;
[build 22](../../../docs/product-operations/build-22.md) for root/cutover problems;
[build 23](../../../docs/product-operations/build-23.md) for material rollout.
Do not read the full historical store-status document to resume one product.

Start with compact context:
```bash
python3 .claude/skills/add-products/product_context.py queue
python3 .claude/skills/add-products/product_context.py current --sku SKU
```
Report eligible count/compact list and blocked/held counts; request `queue --details`
only when actual block reasons are needed. Freeze candidate SKUs in ignored local
batch metadata, excluding blocks/holds. Do not claim the whole queue. Recover
only helper-owned pending transactions; unexplained conflicts block that SKU.
Report pending stock requests; never publish through an unresolved out-of-stock
request. Confirm store/tools and resolve collections, location, publication,
taxonomy and relevant colour references once per batch. Reuse verified operation
shapes; refresh changed, unfamiliar or rejected fields only. Honor tool approvals.

## Per-product workflow

1. **Fresh identity and sources.** Read the current row, not its old submission,
   and require selling price above cost and IN_STOCK. Claim only this NEW SKU
   through `register_ops.py start` with its fresh row hash; reuse agent-owned
   unfinished jobs. Do not adopt unrelated IN_PROGRESS work.
   `product_context.py current` uses the same snapshot and Gallery inspector;
   it supplies current row/gallery hashes, ordered original paths, source hashes,
   shipping weight and saved IDs/review. A known block returns before reading
   source bytes. A usable gallery must match SKU/submittedAt, be complete and
   confirmed/client_confirmed, and have a nonzero source count equal to
   expectedCount/savedCount with every file readable. Inspect **every original**
   before generating, and reference those originals. Never substitute a cover.
   For cloud-only assets request download with bounded retries first.
   For clothing (SAR, SKZ, DUP, RED), check that `current.listingMaterial` names a
   fabric before generating images. If it is blank or gives only a weave or craft,
   ask for the fabric now: the product [cannot publish without a fabric
   label](references/shopify-listing.md#fabric-labels).
   Missing/ambiguous sources need correction on the same SKU via Manage product
   photos. Do not infer physical ownership from album captions; retain blocks.

2. **Images and honest content.** Generate only the category's required final
   4:5 images. Miniatures: two standard images, styled hero then a genuinely wider
   tabletop scene with one plain notebook for illustrative scale. Sarees: hero,
   side, back, complementary worn detail; same model/blouse/textile styling.
   SKZ: five Indian-model worn views in order: hero, side, back, complementary
   front and seated, with straight-cut ankle-length pants per SKZ imagery guidance.
   Dupattas: three Indian-model worn views in order: hero, complementary standing
   pose/drape, then a distinct seated pose showing the dupatta across the lap.
   Other apparel: Indian-model hero and a complementary worn pose/drape.
   Every apparel view shows the finished garment worn, never loose/folded cloth;
   visualize unstitched suits faithfully and disclose that they are supplied
   unstitched. Jewellery: Indian-model wearing close-up hero plus product-only
   tabletop. Other objects: styled hero and useful supporting view.
   Inspect final images against all originals and verify portrait dimensions.
   Before uploading any image with a person, open each final view individually
   at full resolution and apply the [anatomy check](references/product-imagery.md#gallery-and-qa).
   Record a pass for each view and its SHA-256 in `qa.anatomyByView` in
   `image-review.json`. A thumbnail or overall gallery pass cannot substitute
   for these checks. Replace any view with broken or ambiguous anatomy.
   Preserve colour, motifs, borders, shape and included pieces; do not invent
   unseen surfaces, dimensions, origin, functionality or composition. Reject
   unusable sources before spending generations. No speculative variants/filler.
   For sarees, confirm the visible motif repeats and panel layout before the
   first prompt, validate the hero before generating the supporting angles, and
   regenerate only the views that fail QA. See the [SAR imagery rules](references/product-imagery.md#sar--sarees).
   Keep original generated outputs and ignored working copies under
   `product-ops/local/processing/<sku>-<sha256(sku + newline + submittedAt)[:12]>/`.
   Save exact prompts and `image-review.json`: SKU/submittedAt, ordered image
   paths/hashes/views, sourceGalleryRevision/sourceGalleryHashes, QA, pending
   status and later real Shopify file IDs. On resume reuse unchanged image QA;
   changed source/image bytes invalidate it.
   Appending reference photos keeps the previous cover visible; it does not
   approve generated images against the expanded sources. Read added dimensions
   references and use clear measurements to ground scale without guessing axes.
   Requested miniature size guides use the consistent centered, prop-free format
   and exact heading/footer in the MIN imagery reference; track their separate
   approval/upload status without replacing the standard hero/lifestyle pair.

3. **Complete the DRAFT.** Search exact/current and legacy SKU forms before
   creation; compare returned SKUs exactly. Reuse this job's saved draft/media.
   A foreign match or collision blocks the SKU. After a timeout read actual
   Shopify state before retrying; never duplicate products, uploads or stock.
   Follow listing rules for content, taxonomy, collections, colour/fabric values
   and variant. Vendor is Periwinkle By Sherry; one Default Title variant
   (an item in several [colours](references/colours.md) has one variant per SKU),
   current cost/price, tracked inventory, DENY, requiresShipping true, taxable
   false. Use snapshot.shippingWeight in GRAMS; HOM/HFR/ACC need an individual value.
   Category estimates are not measured claims. Initialize quantity once to
   `current.initialQuantity` (1 for legacy rows), using the verified Shopify
   quantity, compare-and-set and persisted idempotency key;
   checkpoint inventoryInitialized. Never restock on resume/publication.
   Save product/variant/inventory/media IDs immediately after each external write.
   Inspect **all** userErrors arrays, including partial successes of combined roots.

4. **Media, audit and READY.** Use the batch's working noninteractive upload
   route; no picker or repeated known-failing widget. Use stable SKU/hash names,
   descriptive alt text and attach existing READY file IDs, not CDN URLs.
   Verify exact media order and actual featured hero ID.
   One full fresh draft query must verify content/SEO, one default variant,
   current prices/cost, quantity/settings, taxonomy/metafields, the fabric
   label names on clothing, intended
   collections without gifts, weight and all required READY images.
   Save the actual complete response privately; print a compact audit summary
   and failures only. Summaries do not replace inspecting/auditing full data.
   Recheck the row, stock requests and source bindings. Use `gallery_ops.py generated`
   with fresh row/gallery hashes and the actual pending review to save durable
   generated images/hero. Record the canonical URL and READY through the helper.
   When separate confirmation is enabled, checkpoint
   `lastError: Awaiting user image confirmation` and refresh the visual Register
   once at this handoff after the previous LIVE and current READY changes.

   Before recording image approval, match every anatomy pass to the exact
   current view and hash. If an attached draft image fails QA, save the failed
   review, replace that view by file ID, verify the new order and featured
   hero, and rerun the full draft audit before approval.

5. **Image review.** When separate confirmation is enabled, show the exact final
   gallery in order with the SKU and selling price. Wait for **one explicit
   user confirmation before publication**.
   READY, a pasted source, elapsed time or batch authorization is not approval.
   Record the actual reply/time against those exact ordered hashes. Reuse approval
   already given for unchanged images; revised images require a new confirmation.
   Do not advance while awaiting this decision unless explicitly redirected.
   An approval reply resumes only this SKU from its saved review/IDs, not setup.

6. **Publish and finish.** Freshly recheck the current row/material, sources,
   pending stock requests and actual Shopify state. Persist the approved review
   durably with `gallery_ops.py generated`, activate and publish to Online Store
   only, then make one fresh full verification query. ACTIVE alone is insufficient.
   Derive the receipt from the **actual** final query, including publication,
   featuredMediaId, weight, descriptionHtml and, for clothing, fabricLabels. Never synthesize success flags.
   Use `register_ops.py publish` to log LIVE. If Shopify succeeded but Register
   failed, report/reconcile the split after re-verification; do not publish again.
   Inspect the durable approved hero: bytes open, correct current source bindings,
   same media ID as Shopify's featured image, original count unchanged.
   Preserve originals, durable generated assets, covers and gallery history.
   Verify the published SKU appears in the Operator's Browse list using the
   [lookup check](references/register-helper.md#operator-lookup). The current
   Register helper maintains this list automatically.
   Clean only temporary workspace image copies after these checks.
   Give the live link, advance to the next eligible SKU, and refresh the visual
   Register cards for the changed SKUs at the next READY/block handoff or batch
   end with `visual_register.py --sku SKU`. Do not report refresh complete until
   it succeeds. Never claim physical NIIMBOT printing occurred.

## Material, holds and recovery

Optional `row.material` is client-supplied composition. If present, include a
labelled, HTML-escaped Fabric / material line in description and use naturally in
the title where useful. Preserve uncertainty/components/coatings; no invented
purity, ratios, certifications or allergy-safety claims. Blank means omit the
claim, but new clothing always needs a [fabric label](references/shopify-listing.md#fabric-labels),
so ask for the fabric instead of publishing without one. Clarify conflicting wording. Verify the actual final descriptionHtml
contains the current material. Keep existing handles/identity on live corrections.

For SKZ, the client may include a two-piece contents instruction in the same
field. Read `current.includedComponents` and `current.listingMaterial`, then
check the original note and photos, including any separately supplied lining.
State the supplied pieces separately in
the description and use only the fabric wording in the Fabric / material line.
See the [SKZ imagery rules](references/product-imagery.md) for omitted pieces.
Clarify ambiguous or conflicting contents before generating.

An explicit request to hold a LIVE SKU as a draft authorizes that status change:
verify DRAFT and Online Store false, then use the helper's `hold` receipt.
Keep its existing URL, publication time, prices, media and stock. Clear manualHold
only on an explicit resume, and obtain approval for any revised gallery.

All shared row changes go through `register_ops.py`; source/generated updates
through `gallery_ops.py`, with fresh fingerprints, logged history and the active
root. Their local lock is not a cross-device iCloud lock; one editor per SKU.
Use saved jobs/transaction intents for recovery. After two targeted retries of
the same unresolved tool/image failure, save the accurate partial state, block
that SKU and continue independent eligible items. Do not broaden permission or
turn an unknown read/quantity into success.
