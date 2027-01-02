# Register helper

Use from the repository root. Default root is the shared iCloud operations folder;
--root may select an isolated fixture or a restored operations folder. It does not
create the operations root and never calls Shopify. No real processing occurs
while updating or testing the skill itself.

```bash
python3 .claude/skills/add-products/register_ops.py queue
python3 .claude/skills/add-products/register_ops.py snapshot --sku PBS-SAR-001
python3 .claude/skills/add-products/register_ops.py start --sku PBS-SAR-001 --expected-sha256 HASH
python3 .claude/skills/add-products/register_ops.py checkpoint --sku PBS-SAR-001 --expected-sha256 HASH --patch PATCH_FILE
python3 .claude/skills/add-products/register_ops.py ready --sku PBS-SAR-001 --expected-sha256 HASH --url https://periwinklebysherry.com/products/example
python3 .claude/skills/add-products/register_ops.py publish --sku PBS-SAR-001 --expected-sha256 HASH --receipt RECEIPT_FILE
python3 .claude/skills/add-products/register_ops.py hold --sku PBS-SAR-001 --expected-sha256 HASH --receipt DRAFT_HOLD_RECEIPT_FILE
python3 .claude/skills/add-products/register_ops.py recover --transaction-id UUID --receipt RECEIPT_FILE
```

Replace HASH with the latest snapshot's sha256, never a submission hash or a value
from a previous row version. Use a new snapshot after each successful transition.
start/ready/publish preserve all fields except productStatus, shopifyUrl and
publishedAt. An explicit draft hold preserves publishedAt, and republication
retains that original time. They copy the old row to register/_replaced/agent-UUID/, write the
usual operator activity event and remove the superseded current-status copy.
Repeating a completed matching transition is a no-op, not another event or reset
of publishedAt. These listing actions never change product submissions, price/cost or stock fields.
Checkpoint both the product ID and its current handle before ready; the URL must
match that handle. A later verified handle correction can update a READY row,
also preserving its old version and logging the URL change.

Price, weight and material corrections, `move-back` and client stock requests are in
[corrections and stock](corrections-and-stock.md). They use the same hashes, history
and recovery, and are the only actions here that change price, weight, material or stock.

## Metadata checkpoints

An explicitly confirmed, unpublished duplicate with no Shopify product can be
retired with `retire-duplicate --sku SKU --expected-sha256 HASH --duplicate-of LIVE_SKU`.
The reservation under `products/_retired` makes the number unavailable in Build
28. The helper archives the row, submission, gallery manifest and job, and keeps
the original assets. Rerun with the same fingerprint to resume an interrupted
retirement. Reconcile Shopify units separately from this command.

PATCH_FILE is a JSON object, not shell code. Supported keys are stage, productId,
variantId, inventoryItemId, handle, imageFileIds, imageHashes,
inventoryIdempotencyKey, inventoryInitialized, manualHold and lastError. Store only metadata,
never image bytes. Shopify IDs and SHA-256 values must have their proper formats.
Product identity cannot change after a checkpoint has established it.

Stages: awaiting_photo, photo_received, images_prepared, draft_created,
inventory_initialized, media_attached, ready, published, blocked. Persist the
returned IDs after each write, and the inventory UUID before its first use.
The job's SKU/submittedAt identity is managed by the helper; the caller cannot
patch register fields through the checkpoint command.

Jobs live in agent/jobs/<sku>.json. A fresh queue resumes only a job matching the
current row's submission identity; unrelated operator-owned IN_PROGRESS rows are
not automatically adopted. On resume, recover missing temporary originals from
the current durable Drive gallery before requesting user help. Verified existing
Shopify media can be reused. Only a missing/unusable durable source needs repair.
A completed published job moved back by an operator is reported for explicit
rework; it is not automatically republished by a later default batch.

## Explicit draft holds

Only a user's request to take a live product off sale authorizes `hold`. First
set the existing Shopify product to DRAFT and read it again. Save a receipt with
sku, productId, canonical url, timezone-aware checkedAt (within ten minutes),
status DRAFT, onlineStorePublished false, current price/cost and a nonempty reason.
The helper logs STATUS_MOVED_BACK and moves LIVE to IN_PROGRESS with stage blocked
and manualHold true. It preserves the original publishedAt, stock, prices, link,
submission, photo references and historical publication receipt.

Queue lists these separately in heldProducts, excluding them from default batches.
An explicit request to resume that SKU permits checkpointing manualHold false;
prepare the refined gallery and obtain its approval before ready/publication.
Recovery of an interrupted hold requires another fresh draft receipt, like
publication recovery. Retrying a completed hold is a no-op.

## Publication receipt

Save this JSON from the actual final Shopify read/checks, with real values:

```json
{
  "sku": "PBS-SAR-001",
  "productId": "gid://shopify/Product/123",
  "url": "https://periwinklebysherry.com/products/example",
  "checkedAt": "2026-11-22T12:00:00+05:30",
  "status": "ACTIVE",
  "onlineStorePublished": true,
  "price": "250.00",
  "cost": "100.00",
  "mediaCount": 2,
  "singleDefaultVariant": true,
  "tracked": true,
  "inventoryPolicy": "DENY",
  "taxable": false,
  "requiresShipping": true,
  "vendor": "Periwinkle By Sherry",
  "categorySet": true,
  "collectionsVerified": true,
  "contentVerified": true,
  "fabricLabels": ["Chanderi Silk"]
}
```

When the row has `initialQuantity`, record the actual `availableQuantity` at the
Shop location from the verified Shopify inventory read. For a Drive-backed
product, also record the actual `featuredMediaId`; it must
match the approved durable hero, and the job's `sourceGalleryRevision` must match
the current source revision. The helper rechecks every durable source/generated
asset hash. A supplied per-item weight requires actual `weightGrams` and
`weightUnit: "GRAMS"` from the final Shopify read. HOM/HFR cannot publish without
an individual value. `snapshot.shippingWeight` resolves per-item overrides and
legacy category estimates without rewriting unknown register weights.

Build 23 adds optional `row.material` text. Existing missing/blank values remain
unknown; transitions retain a supplied value. If material is supplied, include
the actual final Shopify `descriptionHtml` in the receipt. The helper checks its
visible, entity-decoded text contains the current material wording (ignoring
case/whitespace); a stale or missing disclosure rejects publication. This check
does not establish purity, blend percentages or allergy suitability.

New clothing (SAR, SKZ, DUP, RED) also needs `fabricLabels`: the names read back from the
product's Shopify Fabric field, for example `["Chanderi Silk"]`. The helper refuses a
missing or empty list, blank names and names containing `#`. Clothing with an earlier
`publishedAt`, such as a listing returning from a draft hold, is exempt. See
[fabric labels](shopify-listing.md#fabric-labels).

The example is documentation, not a ready-to-use verification. Use a timezone-aware
checkedAt from the current check (valid for ten minutes), exact row SKU/prices,
the checkpointed product ID and the recorded canonical URL. Derived booleans
represent actual field/membership/content checks; never fill them just to pass.
This receipt is an agent assertion backed by tool results, not a cryptographic
proof or an independent Shopify query by the helper.

## Operator lookup

Operator build 32 uses `views/lookup.json` for fast Find and Browse. The current
`register_ops.py` refreshes it from the active folders when a write releases
the lock. Use the latest helper even when resuming a cached batch.

After publication, check that the lowercase SKU appears once in the newline
delimited `live` field and is absent from `photos`. The latter lists gallery
records outside LIVE. Always read the current Register row for status, prices
and identity. The lookup list only identifies which record to open.

If the helper reports a refresh failure or the list is stale, run
`python3 .claude/skills/add-products/register_ops.py refresh-lookup` and
verify the list again. Keep the separate visual Register refresh for covers.

## An old copy of a row

If `snapshot` says it expected one current row and nothing is pending, an old copy may
have come back in a previous status folder. `archive-leftover --sku SKU` clears it only
when it is byte-identical to a row a completed transaction already replaced. The current
row is not touched, the old one stays in `register/_replaced/`, and
LEFTOVER_ROW_ARCHIVED is logged. If it refuses, stop and show the user the differences.

## Interrupted writes

The transaction intent in agent/transactions/ is persisted before row mutation.
For a pending intent, use recover with its exact ID instead of manually deleting
duplicate rows. Known matching destination/log/archive files are reused once.
Unexpected current-row differences stop recovery without overwriting them.
Publication recovery requires a fresh Shopify receipt; never reuse an old checkedAt
after a restart. A complete intent is a no-op when recovered again.

The advisory lock only coordinates local helper processes. It does not turn
iCloud Drive into a distributed database or stop another phone's edit. Row hashes,
matching transaction contents and single-SKU ownership are the concurrency guards.
If an unexplained conflict remains, block that SKU and preserve files for review.
