# Periwinkle – Fix Product

[Build 27](build-27.md) allows the client to correct fabric / material for NEW,
IN_PROGRESS, READY_TO_PUBLISH and LIVE products. Build 26's NEW-only material
restriction caused “Already being listed” before the input prompt. Build 25's
typed-condition import repair and build 26's cover preservation are retained.

**Who runs it:** the client. **Source:** `fix_product` in
[`build.py`](../../product-ops/build/build.py).

## Correct fabric / material

1. Choose Fix Product, the category and existing product number.
2. Choose Correct fabric / material. Enter only known material; leave blank to
   clear it. Review the value and select Save material, or Cancel without saving.
3. The shortcut rereads the latest current row before saving. It preserves the
   latest status, stock, prices, weight and listing fields, and rejects a missing,
   mismatched or replaced submission. The original intake submission and photos
   stay unchanged. MATERIAL_CORRECTED records the prior/current text and actor.
4. Register shows the corrected material. For an already-listed product, the
   operator must separately update Shopify's description and review its title.
   This shortcut does not write to Shopify.

The operator asks an agent for the same correction ([build 32](operator-three-actions.md)).
New Product category pauses do not prevent correcting an existing product.

## Other corrections

- Manage product photos works after listing starts. Add photos preserves the
  existing cover, labelled Previous cover · source review pending. Replacing or
  removing source photos clears it; see [build 26](build-26.md).
- Prices, weight and wrong-SKU cancellation remain NEW-only in Client. After
  work starts, ask the operator to correct prices/weight. For a wrong SKU, the
  operator must first move the product back to NEW.
- Cancelling moves the current row and submission into their `_cancelled`
  folders and logs SUBMISSION_CANCELLED. It does not delete source photographs.
- Finish legacy album linking can finish an interrupted Shared Album reference
  after listing starts. It changes only photo-link/pending metadata; Drive
  galleries are the current photo workflow. Album captions are not edited.

Use the client-owned Periwinkle Operations shared root. Keep retired old-folder
writers stopped; see [current handoff](shared-handoff.md).
