# Periwinkle – Fix Product

**Build 26:** Add photos preserves the existing cover link and source files.
The retained cover stays visible while the expanded gallery awaits review.
Replace/remove operations still clear the cover; see [build 26](build-26.md).

**Build 25 fixes the blank status comparison** reported when selecting material
correction on iPhone. Replace the Client shortcut and retest as described in
[build 25](build-25.md). Client corrections remain limited to NEW products;
started/live products use the Operator correction flow.

Build 23 adds **Correct fabric / material** for NEW products, with preview, confirmation and clearing by blank input. After work starts, ask the operator. See [material rollout](build-23.md).

**Build 22 active — 8 December 2026:** [Periwinkle Operations](build-22.md) is the authoritative shared folder. Both installed roles use separate account references and support their full menus without reinstalling. Client 20 / Operator 21 and their old-folder instructions are historical; keep those writers retired. See [current handoff](shared-handoff.md) for installation and photo migration.

**Who runs it:** the client. **Source:** `fix_product` in
[`build.py`](../../product-ops/build/build.py).

Lets the client correct a mistake while a product is still `NEW`. After that,
work has started, so corrections go through the operator.

## What happens

```mermaid
flowchart TD
    A["Choose a category,<br/>enter the product's number"] --> B{"Valid and in products/?"}
    B -->|No| STOP([Stop with a message])
    B -->|Yes| C{"Status is NEW?"}
    C -->|No| C1[/"Already being listed.<br/>Please message the operator."/] --> STOP
    C -->|Yes| D{"What needs fixing?"}
    D -->|Leave it| STOP2([Stop: no change])
    D -->|Correct the prices| E[Enter both prices]
    E --> F["Copy a corrected caption<br/>Overwrite the row and products/ file<br/>Write PRICE_CORRECTED with old and new"]
    F --> G[/"Prices corrected. Add the new<br/>caption as a comment on the photo."/]
    D -->|Wrong SKU| H{"Yes, cancel it?"}
    H -->|No| STOP2
    H -->|Yes| I["Write SUBMISSION_CANCELLED to the log"]
    I --> J[/"Submission cancelled"/]
    J --> K["Move the row to register/_cancelled/<br/>Move the submission to products/_cancelled/"]
```

## Rules

- Cancelling frees the SKU, so the right one can be submitted, and the wrong one can
  be used again. If it was the category's latest number, New Product suggests it next.
- Nothing is deleted. The cancelled files and the log keep the history.
- Photos already in the album stay there until the client deletes them. A
  shortcut can't do that.
- The album caption can't be edited by a shortcut, so the register is correct
  even if the old comment is still showing.

## After work has started

The operator handles it:
- A wrong price: [Work on Product](work-on-product.md) → Correct a product's prices.
- A wrong SKU: Move a product back to `NEW`, and the client can then cancel it here.

## Finish photo linking (build 17)

Choose category and number, then Finish photo linking. This resumes a pending
Shared Album post using its before-post name snapshot. Wait until the image has
appeared in the target album, then confirm the newly posted image. Several new
images require a client selection and confirmation. Finish this before creating
another product in that same album.

Only photo-links and photo-pending metadata can change in this branch; product
status, prices, stock requests and activity records do not. This photo-only
operation can finish after listing has started. Existing price correction and
SKU cancellation remain restricted to NEW products.
