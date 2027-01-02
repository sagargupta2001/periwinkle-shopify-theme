# Correct a product or handle a stock request

For a change the user names by SKU, or for the client's stock requests. The Operator
shortcut no longer does this work (build 32). Starts no new listings.

Use only `register_ops.py`; never edit Register JSON. Take a fresh hash before each
write, and use one editor per SKU. Commands run from the repository root:

```bash
python3 .claude/skills/add-products/register_ops.py snapshot --sku PBS-SAR-001
```

## Corrections

The user's request naming the SKU and the new value is the approval. Ask if either
is unclear. Client review notes need the user's approval first.

```bash
python3 .claude/skills/add-products/register_ops.py correct-price --sku SKU --expected-sha256 HASH --selling 1450 --reason "Client review"
python3 .claude/skills/add-products/register_ops.py correct-weight --sku SKU --expected-sha256 HASH --weight 0.5kg
python3 .claude/skills/add-products/register_ops.py correct-material --sku SKU --expected-sha256 HASH --material "Silk-cotton blend"
```

- For an accessory's colour name, or a colour saved under the wrong item, see
  [colours](colours.md#later-changes).
- `correct-price` takes `--cost`, `--selling` or both. It refuses a selling price at or
  below cost unless the user confirmed that and you add `--allow-below-cost`.
- `--weight` is the item only, in g or kg. `--weight unknown` and `--material ""` clear.
- They work at every status and change nothing else. The client's original submission
  is kept as sent.

**Then update Shopify** if the result says `shopifyUpdateNeeded: true`: price and cost,
weight, or the Fabric / material line (see [listing rules](shopify-listing.md)). For clothing,
update the [fabric labels](shopify-listing.md#fabric-labels) to match new material wording. Read the
product again to check it. If Shopify fails, say so: the Register is already corrected.
After a selling price change, remind the user to reprint the label. Refresh the product's
card with `product-ops/build/visual_register.py --sku SKU`.

`move-back --sku SKU --expected-sha256 HASH --reason TEXT` returns READY_TO_PUBLISH to
IN_PROGRESS. For a LIVE product, use the [draft hold](register-helper.md#explicit-draft-holds).

The helper also rewrites `views/lookup.json`, the phone's list of LIVE products. If it prints
"Lookup list not refreshed", the change itself is saved: run `refresh-lookup`. Do the same if
a published product is missing from the Operator's Browse.

## Stock requests

```bash
python3 .claude/skills/add-products/register_ops.py stock-queue
```

This is read-only and lists the oldest first. Show the user the requests with any
`problem`, and get their approval before changing stock. Then, one at a time:

1. Read the product's tracked quantity at the Shop location in Shopify.
2. Set the new quantity:
   - `OUT_OF_STOCK`: 0.
   - `IN_STOCK` with `addQuantity`: the current quantity plus that number.
   - `IN_STOCK` without a number: ask how many. It is usually 1.

   Send the quantity you read as the expected old value, so a repeated call fails
   instead of adding twice. Check the current schema for the field name.
3. Read it back and save a receipt:

   ```json
   {"sku": "PBS-SAR-001", "productId": "gid://shopify/Product/123",
    "checkedAt": "2026-12-26T12:00:00+05:30", "tracked": true,
    "quantityBefore": 1, "availableQuantity": 4}
   ```

   A SKU with a `colour` also needs its own `variantId`. `quantityBefore` is needed only with `addQuantity`. Use real values from the reads,
   less than ten minutes old.
4. Record it with the request's `rowSha256`:

   ```bash
   python3 .claude/skills/add-products/register_ops.py complete-stock --request-id ID --expected-sha256 HASH --receipt RECEIPT_FILE
   ```

Leave out `--receipt` only when the product has no Shopify listing. Added stock needs a
LIVE product. If you stopped between steps 2 and 4, check Shopify's inventory history
before changing the quantity again.

To close a request without changing stock, including one whose product was cancelled:

```bash
python3 .claude/skills/add-products/register_ops.py reject-stock --request-id ID --reason "Product was cancelled"
```

Handle a SKU's older request first; the helper insists on it. Completing or rejecting
the same request again does nothing. An interrupted write shows as a pending
transaction: use `recover --transaction-id ID`, never a manual fix.
