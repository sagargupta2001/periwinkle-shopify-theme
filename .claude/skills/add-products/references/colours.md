# Items in several colours

Read this when a record has `colour` and `colourGroup`. Only accessories (ACC) do.

**One SKU per colour, one Shopify product per item.** Each SKU keeps its own row, gallery,
job, images, stock, price and receipt. `product_context.py current` lists the item's other
SKUs in `otherColours`, with their status and Shopify IDs. The user's instructions to process
one of the colours cover that SKU only; ask before adding its NEW colours to the same run.

## Before listing

- Work on all the NEW colours of an item together, one after the other, so that they are
  published as one page. Prepare each colour's own hero and supporting image from its own
  photos. Never recolour one colour's photo to make another.
- Stop and ask if the photos show different designs, not only different colours. Those are
  separate products.
- `queue` reports two SKUs with the same colour in one item. Ask the client which is right.
- A colour saved as a new item by mistake can join the right one before it is listed:

  ```bash
  python3 .claude/skills/add-products/register_ops.py group-colours --sku PBS-ACC-005 --expected-sha256 HASH --same-item-as PBS-ACC-001
  ```

- An individual weight is required. ACC has no category average.

## The Shopify product

Write the title and description for the item, without a colour in the title. List only the
colours that are listed. If material differs by colour, state each SKU's wording.
Check the current schema before the first write; these notes are not a frozen API.

- **One colour:** the normal single Default Title variant. No Colour option.
- **Several colours:** exactly one option, named `Colour`, with one variant per SKU. Use the
  Register's colour as the option value. Shopify can link the option to
  `shopify.color-pattern`, which makes the theme show swatches; do that only when every
  colour already has a matching, correctly named entry. Otherwise use plain values, which
  show as buttons.
- Set each variant's own SKU, price, cost, weight, tracked inventory, DENY and image.
- Put the first colour's hero first in the product's media. Attach each colour's hero to its
  own variant.
- Checkpoint the shared `productId` and `handle`, and that colour's own `variantId` and
  `inventoryItemId`, on every SKU. The helper refuses a second product for the same item, or
  one variant for two SKUs.

## Adding a colour to a live product

A new variant is visible to customers as soon as it is created, so finish everything else first.

1. Prepare and approve the new colour's images.
2. Read the product, and save its variants, options and media as evidence.
3. If it still has a single Default Title variant, use `productOptionsCreate` with
   `LEAVE_AS_IS` and the **existing** colour as the first value. Existing variants take the
   first value. Read back that its variant ID, SKU and stock are unchanged.
4. Create the new variant with quantity 0, so it shows as sold out. Never use a strategy or
   `productSet` input that removes existing variants.
5. Attach its images, audit the page, and record READY.
6. Set its quantity once, then verify and publish the SKU in the Register.

## Receipt

Use the [normal receipt](register-helper.md#publication-receipt) with this SKU's own price,
cost, quantity and weight, and add these from the same Shopify read:

```json
{
  "singleDefaultVariant": false,
  "optionNames": ["Colour"],
  "mediaCount": 4,
  "featuredMediaId": "gid://shopify/MediaImage/1",
  "variantMediaId": "gid://shopify/MediaImage/3",
  "variants": [
    {"sku": "PBS-ACC-001", "colour": "Red", "variantId": "gid://shopify/ProductVariant/11"},
    {"sku": "PBS-ACC-002", "colour": "Blue", "variantId": "gid://shopify/ProductVariant/12"}
  ]
}
```

List every variant, not only this SKU's. The helper checks that no colour is missing, extra
or swapped, that this colour's image is its approved hero, and that there are at least two
images per colour. For an item in one colour, `singleDefaultVariant` is true and `variants`
has one entry. Publish each SKU in the Register with its own receipt.

## Later changes

- **Colour name:** `correct-colour --sku SKU --expected-sha256 HASH --colour "Navy Blue"`,
  then change the option value in Shopify if `shopifyUpdateNeeded` is true.
- **Stock:** change only that SKU's variant. The stock receipt also needs its `variantId`.
- **Hold:** a draft hides every colour. `hold` returns `otherColoursStillLive`: hold each of
  those too. To take one colour off sale, set its stock to 0 through a stock request instead.
