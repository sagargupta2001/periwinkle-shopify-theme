# Accessories and colours (Client build 34, Operator build 35)

29 December 2026. **Passed the operator's iPhone test. Not released.** Installed shortcuts stay on Client 33 or earlier and Operator 32.

The client has a pouch in several colours. Until now every product had one SKU and one
Shopify variant.

## How it works

- **New category:** Accessory, `ACC`. Only this category asks for a colour.
- **One SKU per colour.** Each colour has its own record, photos, quantity, stock and label,
  so Register, Update Stock and Print Product Label work as before.
- **Colours of one item share a `colourGroup`.** It is named after the first SKU and the time
  it was saved, such as `PBS-ACC-001-20261228101500`. If that SKU is cancelled and used
  again, the new product cannot join the old group.
- **An agent lists the group as one Shopify product** with a Colour picker. An item in one
  colour is an ordinary product with no picker. See the skill's
  [colour rules](../../.claude/skills/add-products/references/colours.md).

Only accessory records have the two new fields, `colour` and `colourGroup`. Nothing changes
in existing records.

## What the client does

**New Product → Accessory** asks whether this is a new item or another colour of an existing one.

- **New item:** the usual steps, plus the colour.
- **Another colour of an existing item:** enter the number of any colour already saved, and
  check its photos. Then enter the new SKU number and the colour. The prices, weight and
  material can be copied (**Same details**) or entered again. Quantity and photos are always
  asked, because they belong to this colour only.

Nothing is saved if the colour is blank, is not in English letters, or is the same as the
chosen SKU's colour. The shortcut compares only with that SKU; the agent's queue reports a
colour repeated anywhere in the group.

**Fix Product → Correct the colour** works until listing starts. It appears only for products
with a colour. After that, an agent corrects it.

Accessories have no default weight. One is needed before publishing.

## Settings the live folder needs

New Product refuses a category that is missing from `newProductCategories` in `settings.json`,
so Accessory stays closed until it is added:

1. `settings.json` → `newProductCategories` → `"ACC": "enabled"`
2. `sku-start.json` → `"ACC": 0`

Older shortcuts do not list Accessory, so they cannot change these records or drop their
colour. Install both new builds before adding real accessories.

## How it was checked

- 1,320 simulated runs of every Client flow and the Operator's lookups, on the old and new
  source, for the eight existing categories: no difference in what was saved, moved, shown or
  asked.
- `test_colours.py` covers the shortcut flow. `test_agent_colours.py` covers grouping,
  publication, corrections and stock.
- The phone test below was rehearsed in memory on the contents of the test folder.
- Not covered: a real Shopify product with several colours.

## Test on the operator's iPhone

Use **Client Test** and **Operator Test**. They use only `testing/build-22`, which also needs
the two settings above. Choose **Accessory** each time.

| Step | What to do | Expected |
|---|---|---|
| 1 | New Product → New item: number 1, Red, any prices, 100 g, quantity 4, one photo | Saved as PBS-ACC-001 |
| 2 | New Product → Another colour: item 1, number 2, Blue, **Same details**, quantity 6, one photo | The last screen says "Another colour of: PBS-ACC-001 (Red)" |
| 3 | The same, but enter Red as the colour | "Colour already saved"; nothing is saved |
| 4 | Fix Product → 2 → Correct the colour → Navy Blue | "Colour corrected" |
| 5 | Operator Test → Find a product → 2 | Shows Navy Blue and its photo |

**Result, 29 December 2026:** the operator reported that all five steps passed. The test
folder confirms two linked colours with one photo each, the copied prices, weight and
material, the correction from Blue to Navy Blue, and no third product from the repeated Red.
The real folder has no accessory records.

## Release

1. With the operator's OK, add the two settings to the live folder.
2. Build and sign Client 34 for each account, and Operator 35.
3. With the operator's OK, put the client's copy in Shortcut Exchange.
4. Check the first real item with several colours on the storefront: the picker, each colour's
   photo, and one colour sold out.
