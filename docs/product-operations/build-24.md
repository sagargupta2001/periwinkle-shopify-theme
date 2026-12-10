# Build 24 shared category controls

**Use [build 25](build-25.md) for the next replacement.** It retains this category
policy and fixes an iPhone blank-If comparison in material correction. Build-24
client installation was reported; its evidence below remains historical.

10 December 2026. **A one-time shortcut replacement is required.** Installed
build 22 and prepared build 23 ignore category permissions in shared settings.
After replacement, category pauses/reopening need no further reinstall.

## Configured New Product policy

| Category | New Product |
|---|---|
| Sarees — SAR | Paused pending client reconciliation |
| Miniatures — MIN | Paused pending source-photo corrections |
| Readymades — RED | Paused; unsupported |
| Salwar Kameez — SKZ | Enabled |
| Dupattas — DUP | Enabled |
| Home Decor — HOM | Enabled |
| Home Furnishing — HFR | Enabled |
| Jewellery — JEW | Enabled; unchanged |

Saturday's review is **12 December 2026**. Nothing automatically reopens then;
category reopening and individual processing-block release require explicit
resolution. Existing holds, numbering, products and photos remain intact.

`settings.json.newProductCategories` maps category codes to exactly `enabled`
or `paused`. `newProductCategoryReasons` provides optional messages, and
`newProductCategoryPolicyBuild: 24` records the required capability. Preserve
unrelated settings. The scaffold includes this policy but never overwrites an
existing settings file.

After category selection, New Product reads the policy before suggesting a
number, asking prices, selecting photos or writing anything. Paused categories
show a reason and stop. Missing/invalid settings stop new intake with a setup
message. All category options remain visible in the familiar menu.

Only **New Product** is gated. Register, existing-product photos, corrections,
stock and labels keep their existing rules, so Saturday's repairs remain
available. This does not clear agent blocks or change Shopify.

## Install and verify

Build 24 includes and supersedes the uninstalled build-23 material update.
Replace every writer before material entry: build 22 does not preserve the
optional material field. No new folder reference or operations cutover is needed.

- Client: **Periwinkle Operations → Shortcut Exchange → Ready to Install →
  Periwinkle - Client.shortcut**. Open in Files and choose Replace.
- Sagar: private **Periwinkle Install - Sagar**; replace Client and Operator.

Confirm the menu shows build 24. Try SAR, MIN and RED in New Product; each must
stop before number entry/photos. Try HFR or another enabled category; confirm it
reaches number/price entry, then cancel unless submitting a real product.
Check Register still displays an existing saree's cover/originals and existing
photo management remains available. Complete pending [material phone cases](build-23.md).
Automated tests do not establish actual phone acceptance.

After **both phones' writers are confirmed updated**, raise
`minimumShortcutBuild` to **24** to stop stale writers. It remains **22 during
preparation**, preserving current phones' other operations. Until replacements
and retirement are confirmed, selective blocking is configured but **not yet
guaranteed on installed phones**. A shared-file-only change cannot enforce it on
build 22 without also blocking unrelated operations.

## Verification and recovery

The full suite passes 149 tests, including five category-specific tests for
paused/permitted intake, changed shared policy on the same compiled shortcut,
missing/invalid policy and existing lookup. Seven packaging checks also pass.
Signed graphs, account bindings and staged hashes are verified before handoff.
Client installation was reported on 10 December. A dummy SKZ-006 intake was
observed with one photo, 750 g category estimate and supplied material; the
user requested and received removal of that test and its gallery/history.
The other 149 records and five real SKZ products were preserved. Category pause
tests and operator-phone installation are not yet explicitly confirmed, so
minimum build remains 22 pending every writer's confirmation.

Private build-24 receipts, previous settings, metadata hashes and predecessor
installers remain under `product-ops/local/releases/build-24`. Restore the settings
backup if needed; never reset records or SKU numbering to roll back this change.
