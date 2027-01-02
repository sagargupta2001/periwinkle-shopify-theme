# Shopify listing and publication rules

Read this during product processing. Discover operations and unfamiliar fields
with the connected Shopify schema tools; use the Shopify skill when available.
This file describes merchant rules, not a frozen API schema. Check mutation
userErrors and inspect state after timeouts before retrying.

## SKU identity and retries

Search current and legacy forms, for example PBS-SAR-069 and PBS/SAR/069, then
compare returned SKUs exactly, ignoring case. Shopify search matches loosely.

- No active/draft exact match: create one DRAFT product.
- A matching draft belonging to this job: reuse its ID and complete missing work.
- An ACTIVE match: verify whether this job already published it. If so, reconcile
  the register without changing inventory or duplicating uploads. Otherwise stop
  the affected SKU rather than adopting another product.
- Several active/draft matches, a different job's draft, or an existing link/ID
  mismatch: stop that SKU and report the collision.
- Sagar explicitly authorised rebuilding the archived catalogue with numbering
  restarted at 001. Archived legacy matches may remain historical during this
  rebuild, but must be reported and never edited/reactivated. Create a fresh
  listing only when there is no active/draft exact match. Outside that authorised
  rebuild, do not assume archived SKU reuse is permitted.

Persist productId, variantId, inventoryItemId, handle and media IDs through the
checkpoint helper as soon as each external write succeeds. If creation succeeded
but the checkpoint did not, inspect matching drafts, their creation time and
their actual content before recovering ownership. Ambiguity blocks the SKU.

## Product content

- Title: concise colour, visible motif/craft where certain, and product type.
  No supplier/marketplace brands, “Copy”, placeholders or unsupported claims.
- Description: one or two short HTML paragraphs, grounded in the photo and
  client facts. Fabric, dimensions, dye, origin and care claims need evidence;
  leave optional unknowns out instead of guessing.
- Read `current.listingMaterial` from the Register context. When supplied, add a
  clearly labelled Fabric / material line with the client's wording escaped as
  HTML. Use it in the title where it helps identify the item. Preserve blend
  wording, uncertainty and component/coating distinctions; never infer exact
  percentages, purity, certifications, nickel-free or allergy-safe properties.
  Blank legacy/new values add no material claim. Conflicting composition needs
  clarification. A supplied material is not an allergy-suitability guarantee.
  For authorized material copy updates on existing Shopify products, also read
  the merchant-entered `custom.material` (Fabric / material) text metafield.
  Reconcile differences with current `row.material` before revising copy; do not
  silently overwrite either source. Use the Register helper for any authorized
  row synchronization. Metafield entry alone does not rewrite listing copy.
- For a declared SKZ two-piece set, state `current.includedComponents` in a
  separate customer-facing contents statement. Use the extracted fabric wording
  for the Fabric / material line and fabric metafields.
- For SKZ tailored-look copy, describe the illustrated lowers as pants rather
  than a supplied stitched salwar. Retain the unstitched disclosure and avoid
  asserting pants fabric is included unless supported. Existing product handles
  stay unchanged on this imagery correction. SKZ uses five approved worn views:
  hero, side, back, complementary front and seated, following the SKZ prompt.
- SEO: plain description of 140–155 characters, without price or “buy now”.
  Leave SEO title empty so Shopify uses the product title. Derive the handle
  from the final title and inspect Shopify's actual returned handle.
- Vendor: Periwinkle By Sherry.
- One Default Title variant, no one-value colour/fabric options. An accessory in several
  colours is the exception: follow [colours](colours.md).

Resolve category/collections against the current store. Existing baseline:

| Code | Product type / taxonomy baseline | Manual collection handle |
|---|---|---|
| SAR | Saree / aa-1-23-2-1 | periwinkle-sarees |
| DUP | Dupatta / aa-2-31-4 | frontpage |
| SKZ | Unstitched Salwar Suit / aa-1-23-10 (Salwar Kameez & Suit Sets, verified 24 Nov 2026) | periwinkle-salwar-suit-sets |
| MIN | Miniature / hg-3 | periwinkle-miniatures |
| HOM | Actual visible object; discover taxonomy | periwinkle-ceramics for ceramics; verify other objects |
| JEW | Earrings/necklace/ring; aa-6-6 for earrings, discover others | periwinkle-jewellery-india-hasn-t-seen-yet |
| ACC | Actual visible object, such as a pouch; discover taxonomy | accessories-bags (hidden from menus; decision 6) |
| RED | Actual identifiable ready-made garment; discover taxonomy | Resolve existing appropriate collection |

Validate the baseline against live store/taxonomy data; IDs use the
gid://shopify/TaxonomyCategory/ prefix. Do not create a new collection or change
store structure during a listing run. If a required mapping cannot be resolved
from the photo, client information and existing store, block that SKU and ask a
focused question. Do not ask routinely when the object is identifiable.

Reuse existing product hashtags only when the visible craft/material is clear.
For miniatures add an established material tag where known, since it drives
smart collections. Add no gift tags and no gift-collection membership, regardless
of category or price. Sagar deferred all gifting to a separate future automation
on 22 November 2026. Do not apply the superseded blanket gift rule from decision 2
or ask for gift eligibility while processing intake.
Do not create wf-/album-/processing tags; iCloud remains the workflow authority.

Set plain colour category metafields using existing colour metaobjects. Create
a missing plain colour only when needed and supported by the current schema.
Do not create poetic shade names. Follow current custom-data tool guidance.

## Fabric labels

Every new clothing product (SAR, SKZ, DUP, RED) needs at least one fabric label.
The product page shows the names in Shopify's Fabric field (`shopify.fabric`) under
the title, and a fabric filter will use the same field (decision 51). The helper
refuses to publish new clothing without them.

1. Take the fabric from the client's wording in `current.listingMaterial`. Never
   infer it from photos.
2. If the wording is blank or gives only a weave, craft or place, such as Bhujodi,
   Ikat, Kalamkari or Benarasi, ask the user for the fabric. Record the answer with
   [`correct-material`](corrections-and-stock.md#corrections), keeping the client's
   existing wording. Until it is known, block that SKU and continue with the next.
3. Choose the closest existing Fabric entry (metaobject type `shopify--fabric`).
   Names must match what the client said: "pure Tussar silk" is Pure Tussar Silk,
   "Tussar" is Tussar Silk. Add a new entry only when none fits, in Title Case, with no `#`,
   and with the right base fabric in `taxonomy_reference` so filters group it.
4. For a set, put the kurta's fabric first, then any different pants or dupatta
   fabric. Never list only the pants or dupatta fabric.
5. Set the field on the draft, read the names back from Shopify, and put them in the
   publication receipt as `fabricLabels`.

Miniatures, jewellery, home and accessory items don't use this field.

## Price, inventory and media

Read sellingPrice and costPrice from the current register row before writing
and again before publishing. Configure tracked inventory, DENY overselling,
requiresShipping true and taxable false. Resolve the active “Shop location”
from the store rather than trusting a remembered location ID.

Use `current.initialQuantity` from the Register. Older rows default to 1. Read
current quantities, use the schema's compare-and-set quantity input and a stable
per-job idempotency key, and activate inventory at the location when needed.
Checkpoint inventoryInitialized after success. A resumed ACTIVE listing may have
sold: never set it back to 1. This skill does not process stock requests.

Use the merchant's shipping defaults and per-item overrides, supplied 29 November 2026:

| SKU category | Shipping weight |
|---|---|
| SAR — Sarees | 500 g |
| SKZ — Salwar Kameez | 750 g |
| MIN — Miniatures | 250 g |
| DUP — Dupattas | 250 g |
| JEW — Jewellery | 100 g |
| HOM — Home Decor | Per-item value required; do not use a category average |
| HFR — Home Furnishing | Household textiles; individual weight required, no fixed average |
| ACC — Accessories | Individual weight required, no fixed average |

Write these with measurement.weight.value in grams and unit GRAMS. The category
defaults are shipping averages, not measured product dimensions or customer-facing
weight claims. A later explicit measured shipping weight overrides the average for that
piece. Readymades remain on hold; do not infer a weight for an unmapped category.
For Home Decor, use the client's explicit weight for that SKU; current supplied
values and outstanding SKUs are recorded in
[store status](../../../../docs/store-status.md). Retain an existing verified
individual value on retries. If missing, report it as pending and obtain it
before a new Home Decor listing is published; do not invent a weight. Record
whether a supplied value is item-only or packed when known, and do not assume
packaging is included. Packed shipment weight and dimensions still need checking
at dispatch. Build 22 implements optional item-only weight capture and correction;
use the current register value (snapshot.shippingWeight) over any default. Its
[phone rollout](../../../../docs/product-operations/build-22.md) remains separate
from source implementation. For new Drive-backed publication receipts include
weightGrams/weightUnit and featuredMediaId, bound to the approved current cover.

Attach a premium 4:5 editorial hero plus the category's supporting image. Miniatures
require a wider tabletop lifestyle image with notebook scale context, following
the MIN prompt; disclose illustrative scale when dimensions are unmeasured.
For dupattas prepare three worn views: hero, complementary standing drape,
then a distinct seated pose showing the dupatta across the lap. Keep the same
model and styling. For sarees also prepare full-length side and back worn views, with gallery order
hero, side, back, complementary worn detail/view. Keep the same model and styling;
source limits for the pallu and rear angle are in the category prompts.
Use an Indian model for apparel/jewellery and a styled product scene for objects,
following [the category prompts](product-imagery.md). Apparel details must show
the finished garment being worn. Preserve useful existing details that meet this
rule when adding a hero. Inspect the sold item's colour, pattern, border and shape
against the source; the model/setting must not introduce false product facts.
All apparel gallery images must show the model wearing the finished product;
never use uncut-cloth presentations or fabric-only views. Apparel supporting images
should show a distinct pose or drape that adds useful detail, not just a zoom or
crop of the hero. Jewellery uses a close-up of an Indian model's face wearing
the piece as hero and a product-only aesthetic tabletop image second. Use stable SKU/hash filenames and
descriptive alt text. Put the hero first and
verify its actual featured media ID; adding it last does not feature it. Persist
file IDs; attach existing files using
reference attachment, not their CDN URL, so Shopify does not make another copy.

## Publication

Before publication verify content, SEO, variant/SKU, fabric labels on clothing, current cost/price, inventory
settings, quantity, the full category image set (four for new sarees, five for
SKZ, three for DUP, two for other categories), vendor, taxonomy, applicable
colour/fabric values, manual collection membership and absence of gift tags or
gift collections. Pending out-of-stock requests or an OUT_OF_STOCK register row block intake.
When `material` is present, verify it against the actual Shopify description and
include that read's `descriptionHtml` in the publication receipt. A title alone
does not replace the labelled description disclosure. Recheck the current row
after corrections; preserve the established handle for an existing listing.

After the audited draft is ready, follow the active image review procedure in
the skill. Record approval for the exact ordered image hashes. A revised set
needs a new review. When separate confirmation is enabled, keep the listing in
DRAFT until the user approves the final set.

With approval, set ACTIVE and publish to the Online Store only, then query the actual publication
state using the current schema. Do not publish other sales channels implicitly.
Build the canonical custom-domain link from the returned handle. Record the
verification receipt only from fresh tool results, then update the register through
the helper. If activation succeeded but publication failed, keep the accurate
partial state and resume publication rather than recreate the product.

After the batch audit duplicate titles/SKUs, reused descriptions, missing product
types and weights against these defaults; report pending Home Decor weights.
Print/Add in NIIMBOT and physical
attachment of labels remain client actions; a generated image is not proof of print.
