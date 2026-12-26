# Operator build 29: three actions and faster lookups

26 December 2026. **Operator only.** The Client stays on build 28 and needs no
reinstall. Signed privately; not yet tried on an iPhone.

## What the Operator does now

The first menu is the whole menu:

1. **Find a product:** category, number, then the details.
2. **Browse products:** status, category, then pick from the list.
3. **View or manage product photos:** category, number, then view, or add,
   replace or remove photos.

The details keep their actions: copy the SKU or Shopify link, prepare a label, or
go to that product's photos. Finding and browsing write nothing. Photo changes
write only the gallery, its files, its history and the activity log.

## Who does the removed work

Everything else now goes through an agent: give it the SKU and the change. Each
action checks the row first, keeps the old version in `register/_replaced/` and
writes the activity log.

| Removed from the Operator | Agent route | Before this change |
|---|---|---|
| Start a new product | `register_ops.py start` | Already there |
| Add or fix a Shopify link | `ready` | Already there |
| Publish Products, or "it's live" | `publish`, after checking Shopify | Already there |
| Move a LIVE product back | `hold`, after making it a draft in Shopify | Already there |
| Move READY_TO_PUBLISH back | `move-back` | **Missing, added** |
| Correct prices | `correct-price`, any status | **Missing, added** |
| Correct weight | `correct-weight`, any status | **Missing, added** |
| Correct material | `correct-material`, any status, can clear | Only for agent-started products, **extended** |
| Process Stock Requests | `stock-queue`, `complete-stock`, `reject-stock` | **Missing, added** |
| Export to Numbers | `read_register.py` reads every product | No CSV file maker |

Still open:

- **No one-step CSV export.** An agent can read the register and make a table when
  asked. The files already in `views/` stay, but no longer refresh.
- **Nothing moves a product back to NEW.** The agent keeps it IN_PROGRESS. Ask for
  this to be designed if it is ever needed.
- **The cover index and Problems list** are refreshed by the agent
  (`visual_register.py`) and can be opened from Files or Client → Register.

An agent can also clear an old copy of a product left behind in an earlier status folder
(`archive-leftover`). On 26 December 2026 this cleared leftover READY_TO_PUBLISH copies of
PBS-SKZ-163, PBS-SKZ-164, PBS-DUP-037 and PBS-DUP-071. Each matched its archived version
exactly, and the LIVE rows did not change.

Commands: [corrections and stock requests](../../.claude/skills/add-products/references/corrections-and-stock.md).

## Why lookups were slow, and the fix

Build 28 already read only one product record per lookup. The time went on the
file *names*: for every file in every folder it ran several separate actions, and
Shortcuts is slow per action. With 487 products, browsing ran over 14,000. It also
searched for the product twice, and loaded every full-size photo before showing the
details.

Build 29 reads all of a folder's names in one action and picks the matches in one
more. It finds the product once. Details show one photo: the cover, or the first
original if there is no cover. **View photos** still shows them all.

There is no index or cache, so nothing can go out of date. Each run lists the
folders and reads the product's own record.

Actions run, before and after:

| Lookup | 487 products | about 1,000 | about 5,000 |
|---|---|---|---|
| Find a LIVE product | 2,405 → 266 | 4,449 → 266 | 20,453 → 266 |
| Find a NEW product | 2,394 → 294 | 4,438 → 294 | 20,442 → 294 |
| Browse everything | 14,117 → 303 | 28,425 → 303 | 140,453 → 303 |
| Browse live sarees | 11,713 → 307 | 23,491 → 307 | 115,597 → 307 |
| View photos | 2,366 → 251 | 4,410 → 251 | 20,414 → 251 |

Photos loaded with the details: a median of 10.4 MB before and 2.2 MB after,
across the 473 galleries on 26 December 2026.

The counts come from running the generated shortcuts in the test harness on made-up
products shaped like the live register. **They are not iPhone timings.** Listing a
folder still takes longer as it grows, and a photo that is not on the phone still has
to download.

## Install (operator's iPhone only)

1. In Files, open **Periwinkle Install - Sagar → Build 29** and tap
   **Periwinkle - Operator**.
2. Choose **Replace**. Leave the Client tile alone.
3. Open it. The menu says **build 29** and shows the three actions.

To go back, install Operator from the **Build 28** folder. No data changed, and the
shared minimum build stays at 22.

## Check on the iPhone

Time steps 1–3, and compare with build 28 before replacing it if you can.

1. **Find** a live product: the right SKU, prices and one photo.
2. **Browse → All statuses → All categories:** the list appears, and picking an item
   opens that same product.
3. **Browse → Live → Saree:** only live sarees are listed.
4. **Find** a number that does not exist: "Product not found".
5. **View or manage product photos → View photos:** the cover and all originals.
6. **Manage product photos → Cancel:** nothing changes.
7. From a product's details, **Prepare SKU label** opens NIIMBOT.

These steps matter because a Mac cannot prove them: picking from a list made by Match
Text, reading many file names in one action, and the speed itself.
