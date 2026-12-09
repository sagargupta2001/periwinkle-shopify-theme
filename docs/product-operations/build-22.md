# Product operations build 22

**Active release, 8 December 2026, 21:17 IST.** The client confirmed that
Client → Register opens PBS-SAR-001's cover and original on her own phone.
Sagar then confirmed both parties had stopped/retired old writers and authorized
the switch. The new **Periwinkle Operations** root is active; the Mac pointer
and both installed build-22 roles now use it. No reinstall is required.

Cutover `04f3cd3395b64f52a60b1d8608c68c09` backed up 1,643 source files, reconciled 102 prepared
files and preserved **149 products (53 LIVE, 8 IN_PROGRESS, 88 NEW), 22 galleries,
30 originals and 7 covers**. Registers compare equal with no reader problems or
pending stock requests. The old root is retained with `mode=retired`; Mac helper
writes there are blocked. Retiring old native tiles remains essential; this is
not a filesystem read-only permission change. No Shopify writes were made.

Private backup and activation/readback evidence:
`product-ops/local/migrations/build-22-cutover-20261208-211117/`. The shared receipt is `migration/activation.json`.
The staged snapshot is historical after activation. Preserve the local
`product-ops/local/operations-root.json` pointer; do not remove it or set an
environment override back to the retired root. The unrun cases in
[the phone matrix](build-22-phone-tests.md) remain pending; the client read pass
and folder switch do not assert a complete end-to-end device test pass.

## Decisions implemented

- The client owns **Periwinkle Operations** in iCloud Drive and shares it with
  Sagar. A real Mac filesystem write/read probe passed; Sagar also confirmed
  that the client saw a folder he created. Do not interpret a sandboxed macOS
  writable-metadata result as evidence that sharing is read-only.
- **Home Furnishing uses HFR**, beginning at `PBS-HFR-001` if no HFR products
  exist. It covers bedding, cushion covers, table linen, curtains, rugs and
  comparable household textiles. Decorative objects remain Home Decor/HOM;
  garments retain their apparel categories. A furnishing set is one SKU when
  sold as one product. Resolve Shopify taxonomy by the actual item; category
  creation does not authorize changing existing store navigation or collections.
- New weights mean **item only**, in grams. Accept plain grams, `500 g` or
  `0.5 kg`. The field is optional. A positive per-item value overrides the
  existing category estimate. Accepting a default records `category_estimate`,
  not a measurement. A correction records `entered`. Blank is null/unknown.
  Do not relabel historic weights with an unproven packaging basis.
- Estimates remain SAR 500 g, SKZ 750 g, MIN/DUP 250 g, JEW 100 g. HOM and HFR
  have no fixed average; obtain an individual value before publishing a new
  product in those categories. Readymades retain the existing listing hold.
  Packed parcel weight and dimensions are checked at dispatch.

These choices replace the tracker’s code/scope/weight-basis questions; rollout
is still subject to actual device verification.

## Intake and correction

Client → New Product suggests category/SKU and weight using the text keyboard
so the default is visible. The client can change either. After prices and photo
selection, the entire source gallery is previewed and the SKU, prices, weight
and count are confirmed together. Select photos of one physical piece; include
its physical SKU label where possible.

The current NEW row is saved first. All original image files are copied to
`gallery-assets/<sku>/<revision>/`, preserving their real extension. The complete
manifest goes to `galleries/<sku>.json`, with an immutable history copy, before
the final `products/<sku>.json` submission marker. Register JSON contains
metadata only. Cancelling an optional album Share sheet cannot lose Drive
originals. The Shared Album is now optional for new intake.

An interrupted copy leaves a visible NEW row. Use Client → Fix Product →
Manage product photos to select the complete gallery again and finish the
submission. Do not create another SKU. Fix Product can correct a NEW product’s
weight or prices; Operator → Work on Product can correct weights after work
starts. The current row is authoritative; original submission prices may differ
after correction. Every row writer retains weight/basis/source.

Manage product photos now offers Replace one photo, Remove one photo, Add
photos and Replace entire gallery. Single-photo edits identify the image by its
position and preview it, then show the proposed final gallery for confirmation.
Unchanged paths, asset IDs and existing hashes are retained; only new selections
are copied. Every committed change retains the prior revision/actor/reason and
resets generated-image approval/cover. Cancelling leaves the current gallery
unchanged, although unreferenced copies made for preview may remain. A stale
revision or changed submission stops the commit. A missing/pending gallery still
uses complete replacement to recover intake. The Mac helper also supports edits. Mac imports reject identical photos
assigned to two SKUs or repeated in one selection. Phone-selected sources are
hashed and duplicate assignments surfaced by the Mac audit before processing.
Duplicate detection does not decide physical ownership.

Legacy one-photo album links remain available as a fallback; they do not become
verified complete galleries automatically. SAR-009/SAR-011 and the miniature
identity/missing-photo blocks remain until the client verifies them.

## Generated cover and browsing

`gallery_ops.py inspect --sku SKU` returns the current manifest fingerprint,
source revision and ordered source hashes. Read every original before image
generation. Bind `image-review.json` to `sourceGalleryRevision` and
`sourceGalleryHashes`, as well as SKU, submission and ordered generated hashes.

`gallery_ops.py generated` copies the reviewed generated images into durable,
content-addressed storage. Its first image must be the hero. Pending heroes
are labelled Draft image; approved heroes become the cover. Save actual Shopify
media IDs and verify the featured ID at publication. A cover never implies LIVE.
Temporary working-file cleanup must not delete durable Drive assets.

Both roles can browse current product details, including the current source
photo count and cover state, and open the cover followed by all originals. A
missing generated hero is shown inline as Cover pending; it no longer interrupts
viewing the originals with an alert. Client’s first-menu option is **Register**
(Client Test 4). Browse by category/status or find a SKU to read current details
and images; this view does not write product records. The offline
cover index/Problems view is explicitly a **snapshot**, not a live dashboard:

```bash
python3 product-ops/build/visual_register.py --root "/path/to/active operations"
```

It writes self-contained `views/visual-register.html` and `views/problems.json`,
with status/category/search filters, prices, photo counts, weights and agent
block reasons. Refresh it after updates. Current shortcut product details read
the authoritative row independently. Phone rendering of the HTML remains a
device test; Browse/Find does not depend on JavaScript.

### Historical photo-preparation phase (before activation)

Sagar's permanent **Periwinkle - Client** and **Periwinkle - Operator** bundles
use his new folder reference and real records, with no test-folder redirection.
They replace his deleted Test app tiles. Both Register Browse/Find paths accept
the staged root. Operator → Work on Product → View or manage product photos
also accepts staging, saving only gallery originals/manifests/history. Current
row/submission and the production activity log are unchanged by staged edits.
All other product actions and register exports still require active mode.
After coordinated activation the same installed files support their full menus;
the client receives a separately signed copy bound to her own account.

Photo preparation is an explicit pre-cutover phase, not a claim that remaining
device cases or two-account sync passed. Run `reconcile-preparation` with a fresh
private backup before refreshing the staged snapshot. It rejects record drift,
changed immutable assets, and galleries assigned to a changed original submission.
Refresh preserves reconciled prepared galleries while updating current prices,
stock and status from the old authoritative root. A conflicting source-gallery
change stops for review. See [shared handoff](shared-handoff.md).

## Safety changes

- Every operational flow checks root ID, schema, active/staging mode and minimum
  shortcut build before writing. `agent/tmp` is Mac-only scratch and is excluded
  from the phone folder requirements; shared jobs/transactions remain required. A newly initialized root starts in staging mode.
- Lookup clears previous row variables; missing rows and SKU mismatches stop
  stock/correction writers. Missing/cancelled stock requests can be explicitly
  rejected without changing any product. A pending stock request prevents another for that
  SKU. Process Stock Requests reviews the oldest request per invocation, then
  is run again for the next one.
- Product CSV export skips placeholders/conflict filenames, deduplicates by
  furthest status and escapes CSV values. Weight columns and writer build are
  included. The Problems snapshot reports existing row/orphan/gallery conflicts.
- Re-running manual publication clears a stale READY copy without replacing a
  LIVE row’s first publication timestamp. Agent transactions retain their prior
  journal-based recovery and now preserve per-item weights and source revisions.
- New Drive-backed agent publication requires the approved current gallery,
  unchanged asset hashes, matching Shopify featured media and supplied weight.
  Original album links and legacy missing weights remain readable.

## Migration and account references

The cutover above is complete. The commands in this section document the
pre-activation procedure; do not refresh the active folder from its retired
archive. Helpers resolve `PERIWINKLE_OPERATIONS_ROOT`, then the ignored
`product-ops/local/operations-root.json` pointer, then the legacy root. There is
no automatic switch based only on the new directory’s existence.

```bash
python3 product-ops/build/migrate_operations.py stage \
  --source "/path/to/Periwinkle Product Operations" \
  --target "/path/to/Periwinkle Operations" \
  --backup "product-ops/local/migrations/unique-run/backup"
python3 product-ops/build/migrate_operations.py verify \
  --receipt "/path/to/Periwinkle Operations/migration/snapshot.json"
```

Staging requires fully downloaded files and no pending agent transactions. It
backs up every source file, checks hashes, preserves SKU starts/status/stock/logs
and upgrades only the destination settings/new category start. The source is
never changed. A file that cannot hydrate within 15 seconds stops the snapshot
with its path; open/download it before retrying. Never ignore a missing backup
or turn a partial copy into an active root.

If the old root changes afterwards, stop writers and refresh using the existing
receipt and a **new** private backup:

```bash
python3 product-ops/build/migrate_operations.py refresh \
  --source "/path/to/Periwinkle Product Operations" \
  --target "/path/to/Periwinkle Operations" \
  --backup "product-ops/local/migrations/unique-refresh/backup" \
  --receipt "/path/to/Periwinkle Operations/migration/snapshot.json"
```

Refresh rejects independent edits to the staged copy, archives changed/deleted
inactive versions, and reconciles the current source. An interrupted stage or
refresh is never automatically activated; preserve its backup and investigate.

On **each person’s own iPhone**, export a temporary shortcut with one
Get Contents of Folder action selecting the actual Periwinkle Operations shared
folder. Save privately as `client-folderref-build-22.shortcut` and
`operator-folderref-build-22.shortcut`. Old references cannot be renamed or
edited to impersonate the new account binding. The generator refuses old-folder
bindings. Build/sign each role with its own fresh reference, inspect the signed
graph, retain predecessors privately and stage only the client-bound installer.

Prepare the isolated phone fixture under the staged root:

```bash
python3 product-ops/build/prepare_fixture.py "/path/to/Periwinkle Operations"
python3 product-ops/build/build.py product-ops/local/operator-folderref-build-22.shortcut product-ops/local/releases/build-22/operator-phone-test --role all --fixture
```

The Test copies are named **Periwinkle - Client Test** and **Periwinkle - Operator
Test**, preserving the installed production tiles. For the first test phase both use Sagar's new account reference and direct every
operation to `testing/build-22`; that folder
must have the fixture marker. Fixture records cannot enter the agent's listing
workflow. No additional account references are needed for this test namespace.
Fixture files do not count as production snapshot drift; actual staged-record
changes still block cutover. Do not change Shopify while exercising Test copies.

First test **both roles on Sagar's phone**, following the
[operator phone checklist](build-22-phone-tests.md). Client-account signing and the
client call follow that pass. Record actual results
for JPEG/HEIC multi-selection and extension preservation, partial-copy resume,
weight defaults/override/blank/kg/correction, HFR numbering, all stock/status
transitions, history, source-change approval invalidation, cover display and
legacy links. Test two-way writes against the actual new shared root using the
reference shortcuts. No Mac test substitutes for those results.

For final cutover, stop both writers, refresh/reverify, replace/retire old
shortcuts on both accounts, and provide the actual phone-test receipt to
`migrate_operations.py activate`. It checks the migration ID, both separate new
references and recorded two-account/build tests before changing destination mode
and the Mac pointer. Old installed shortcuts do not understand the new guard:
retiring them is a manual requirement. Verify one controlled real product after
activation. Do not run both roots as authoritative registers.

## Historical staging evidence (superseded by activation above)

On 8 December 2026, migration `43cb1c849ae9487a9dba0e43fb4f3949` copied and
hash-checked **1,646 source files** into the client-owned root. The verified
private backup is `product-ops/local/migrations/build-22-2026-12-08/backup`.
The shared receipt is `migration/snapshot.json`. The staged and original registers
compare equal: 149 rows (53 LIVE, 8 IN_PROGRESS, 88 NEW), no pending stock requests
and no register-reader problems. The active Mac root remains the original folder;
new settings remain `mode: staging`. Historical photo identity blocks are retained.
Reverify/refresh before eventual cutover; this snapshot is not a permanent freeze.

## Earlier test evidence (remaining cases stay open)

Generator/action-graph tests and real-filesystem fixture tests cover weights,
complete source saving, immutable assets/history, stale approval, duplicates,
root guards, stock lookup/order, migration hashes and preservation of originals.
Use the bundled Python runtime with Pillow, pypdf and ReportLab for the full
suite. On 8 December 2026, **113 tests passed** and `git diff --check` passed.
Client Register Browse/Find execution tests verify details, three previews and
no record writes. Test 3 count/inline-cover display and replace-one passed on
Sagar's phone: Photo 1 changed, photos 2/3 and the row retained their hashes,
and the previous manifest and old Photo 1 remain available. Client Test 4 adds
Register as the first menu; keep Operator Test 3. Remaining matrix cases and
client-account verification are pending; this is not a complete rollout pass.
