# Operator build 32: three actions and faster lookups

26 December 2026. **Operator only.** The Client stays on build 28 and needs no
reinstall.

Tried on the operator's iPhone the same day:

| Build | Entering the number → photo |
|---|---|
| 29 | 10–12 seconds; the source photos no longer opened after the cover |
| 30 | About 4.3 seconds; source photos restored |
| 31 | **Under 0.2 seconds**, using the lookup list |

Build 32 is build 31 without its temporary speed check.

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

Build 30's speed check, on the iPhone, showed what was left:

| Stage | Seconds |
|---|---|
| Setup check, before the questions | 3.0 |
| **Listing the 377 files in `register/LIVE`** | **4.0** |
| Everything else until the cover was loaded | 0.3 |

Build 31 therefore keeps a short list instead of listing that folder.

### The lookup list

`views/lookup.json` holds the names of the LIVE products and of the other products
that have a photo record. The agent helper (`register_ops.py`) rewrites it from the real
folders at the end of every change, because only the helper moves products into or out
of LIVE. The Client never does.

- **It only says which record to open.** Status, prices and photos always come from the
  product's own record.
- **Find still works if the list is missing, old or unreadable.** It lists the folders, as
  build 30 did, and is slower. A product that is not on the list is searched for in every
  status, with LIVE last.
- **Browse shows LIVE products from the list.** If the list is old, a newly published
  product is missing from Browse until the list is rebuilt. This can happen if an agent
  publishes with a helper from before this change.
- **One rare failure:** if a product was just taken off LIVE and the phone has not synced
  the new list, iPhone may stop with a missing-file error. Nothing is changed; try again
  after it syncs.

Rebuild the list at any time:

```bash
python3 .claude/skills/add-products/register_ops.py refresh-lookup
```

The setup check no longer lists the shared folder before a lookup. It opens the settings
directly and checks for missing folders only before changing photos.

On the iPhone the setup check fell from 3.0 to 0.3 seconds. The phone also has to download
the list again when it changes: that check once took 5.3 seconds, and the next two 0.3.

For a live product, after the number is entered:

| | Build 29 | Build 30 | Build 32 |
|---|---|---|---|
| Actions before the photo | 121 | 85 | 72 |
| File names listed | 850 | 377 | 0 |

A NEW, in-progress or ready product lists about 120 names. These counts stay the same for
a live product at 5,000 products. In all, finding a live product runs 207 actions, against
2,405 in build 28, and browsing everything 253, against 14,117.

**Speed check.** Set `TIMED = True` in `build.py` to add **Copy speed check** after the
details. It copies the time each stage finished, to find the slow one on a real iPhone.

The action counts come from running the generated shortcuts in the test harness on made-up
products shaped like the live register. The seconds are
from the operator's iPhone. A photo that is not on the phone still has to download.

## Install (operator's iPhone only)

1. In Files, open **Periwinkle Install - Sagar → Build 32** and tap
   **Periwinkle - Operator**.
2. Choose **Replace**. Leave the Client tile alone.
3. Open it. The menu says **build 32** and shows the three actions.

To go back, install Operator from the **Build 31** folder. The shared minimum build stays at 22.

## Check on the iPhone

1. **Find** a live product: the right SKU, prices and the cover, then all source
   photos.
2. **Browse → All statuses → All categories:** the list appears, and picking an item
   opens that same product.
3. **Browse → Live → Saree:** only live sarees are listed.
4. **Find** a number that does not exist: "Product not found".
5. **View or manage product photos → View photos:** the cover and all originals.
6. **Manage product photos → Cancel:** nothing changes.
7. From a product's details, **Prepare SKU label** opens NIIMBOT.

These steps matter because a Mac cannot prove them: picking from a list made by Match
Text, and changing photos. The operator tested build 32 on 26 December 2026.
