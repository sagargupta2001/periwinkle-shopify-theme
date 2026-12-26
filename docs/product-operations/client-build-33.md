# Client build 33: faster lookups

26 December 2026. **Passed the operator's iPhone test. Waiting to be installed on the client's
iPhone**, which keeps its current version until then. Operator build 32 is unchanged.

## What changes

The Client now uses the same lookups as the [Operator](operator-three-actions.md#why-lookups-were-slow-and-the-fix),
including the list of LIVE products that the agent helper maintains.

| Client action | Actions run, build 28 → 33 |
|---|---|
| Register → Browse products | 14,116 → 252 |
| Register → Find a product | 2,404 → 201 |
| Fix Product → Manage product photos (NEW product) | 2,387 → 289 |
| Update Stock, for a LIVE product | 283 → 115 |
| Print Product Label, for a LIVE product | 287 → 119 |
| Fix Product, up to its menu (NEW product) | 287 → 172 |

These counts come from the test harness on made-up products shaped like the live register.
They are not iPhone timings.

- **LIVE products open from the list.** Update Stock, Fix Product and Print Product Label
  no longer list the LIVE folder for them, which took 4 seconds on the operator's iPhone.
- **Fix Product and Update Stock still list the folders for other products**, LIVE first.
  While a publication syncs, a phone can hold the new LIVE record, the old READY record
  and the old list. Saving to the old record would bring it back.
- **New Product keeps its numbering and duplicate checks.** A SKU counts as free only
  after every register folder was listed. A wrong list cannot free a used SKU.
- **The folder check moved.** Lookups skip it. A flow that saves runs it before it saves,
  and in New Product and Fix Product before you enter the details.
- **Messages** no longer mention the Operator's removed Work on Product menu.

The old lookup code is gone, so both shortcuts share one version (`quick_lookup.py`).

## How it was checked

- Every Client flow was run on the old and new source: 408 runs, with correct, missing, old
  and wrong lists, and leftover copies. **What was saved, moved and left in the folder was
  the same in all of them.**
- Four runs showed something different on screen. All were Find or Browse with a badly
  outdated list and a leftover copy, as in the Operator.
- `test_client_lookups.py` keeps the important cases.

## Test on the operator's iPhone

Use **Periwinkle Install - Sagar → Build 33**.

1. **Periwinkle - Client** uses real records. Only look things up with it: Find, Browse,
   and Print Product Label.
2. **Periwinkle - Client Test** uses `testing/build-22`, never real records. Use it for
   everything that saves: Fix Product, Update Stock and New Product.

To go back, install Client from **Build 28**.

**Result, 26 December 2026:** the operator reported that every test passed. In the test
folder, the records confirm a material correction, a price correction, an added photo, a
stock request for 3 and a new product with its photo. Each was saved with its log entry from
build 33. The real folder has no build 33 writes. No timings were recorded.

## Release to the client

The client's signed copy goes in **Shortcut Exchange → Build 33** in the shared folder. The
operator approved this on 26 December 2026 and will install it on the client's iPhone during
a call. **Installation is not confirmed yet.**

1. Before replacing anything, note which build the client's menu shows. The records confirm
   only build 26. From 26, this also brings build 27's material corrections and build 28's
   quantities and restock requests.
2. Install from **Build 33**, not **Ready to Install**, which still holds build 27.
3. Check that the menu says build 33, then find a product. Record the result here.
4. Leave the shared minimum build at 22, so older versions keep working.

To go back, install the client's copy from **Shortcut Exchange → Build 28**.
