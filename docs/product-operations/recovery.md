# Creating and recovering Periwinkle Operations

The client-owned **Periwinkle Operations** folder is authoritative. Build 22 is
the baseline minimum; the client reports build 26 installed. Build 27 adds
material corrections for existing products and is signed/prepared, with native
acceptance still pending. Sagar’s installed role versions remain unconfirmed. Do not
recreate or activate a root just to install an update. See [build 22](build-22.md),
[build 27](build-27.md) and
[the current handoff](shared-handoff.md).

Source code recreates the folder scaffolding and shortcut logic. Actual records,
prices, stock, source photographs, generated covers and account bindings need a
private data backup. Shopify media cannot recreate originals or operational
history. See [backup options and restore acceptance](backup.md).

## Create a genuinely new operations folder from scratch

1. The **client** creates `Periwinkle Operations` at the top level of her iCloud
   Drive, outside the app-owned Shortcuts folder. She shares it with the operator
   as an invited participant who can make changes. She remains the owner.
2. Both accounts accept/open that same folder in Files. On the operator's Mac,
   locate its actual filesystem path. A same-name local directory is not proof
   that it is the shared folder. Verify a disposable file written by the operator
   is visible to the client, then remove only that probe.
3. Scaffold the verified shared folder with an explicit destination:

   ```bash
   python3 product-ops/build/setup_folder.py "/actual/shared/path/Periwinkle Operations"
   ```

   The no-argument command uses the operator's default iCloud path, which does
   **not** create client ownership/sharing. Prefer the explicit path for setup.
   The helper adds missing directories/placeholders and creates settings/SKU
   starts only when absent. It preserves existing records, galleries and settings.
4. A fresh root starts with schema 2, root ID `periwinkle-operations-v2`, current
   minimum shortcut build **27** and mode **staging**. Its New Product policy
   pauses SAR/MIN/RED and enables SKZ/DUP/HOM/HFR/JEW. Restore any later explicitly
   agreed policy from backup; do not infer category reopening from a date.
   Zero SKU starts are only
   correct for an entirely new catalogue. Set each category's high-water mark
   from all previously allocated identifiers, including Shopify and cancelled
   records, before intake. Home Furnishing is HFR; it starts at 001 only if unused.
5. On **each account's own iPhone**, export a one-action Get Contents of Folder
   shortcut selecting this actual shared root. Use the client's export for her
   Client installer and the operator's export for his roles. Identical filenames
   do not make account references interchangeable. Follow
   [building and signing](building-and-signing.md#build-all-workflows-from-scratch).
6. Test both bound bundles in an isolated fixture, plus current-root Register
   reads, image previews and a disposable two-way Files probe. Test intake,
   single-photo editing, weights/material, corrections and stock/status retention
   in the fixture. Retire older writing shortcuts before real writes. Record
   actual phone results rather than treating generated-graph checks as device tests.
7. Activation is an explicit operator step after evidence is reviewed. For a
   **new empty system only**, preserve a pre-activation settings copy, set that
   root's `settings.json.mode` to `active` and create the ignored Mac pointer
   `product-ops/local/operations-root.json` with:

   ```json
   {"rootId":"periwinkle-operations-v2","activeRoot":"/actual/shared/path/Periwinkle Operations"}
   ```

   Keep the current schema/build guards. This is not a migration command: when
   moving/restoring existing data, use the recovery steps below and never enable
   empty counters over an existing catalogue. The existing live root already has
   a valid pointer and must not be switched for routine updates.
8. Take a verified full backup and complete an isolated restore drill before
   relying on the new system. Record the source count, register count, hashes,
   root selection and tested backup timestamp privately.

## Scaffold created by setup

```text
Periwinkle Operations/
  settings.json
  sku-start.json
  products/                         # original submissions
    _cancelled/
  register/                         # current rows + retained versions
    NEW/
    IN_PROGRESS/
    READY_TO_PUBLISH/
    LIVE/
    _replaced/
    _cancelled/
  stock-requests/
    PENDING/
    COMPLETED/
    REJECTED/
    _handled/
  log/
  views/                            # derived CSV/visual snapshots
  galleries/                        # current per-SKU manifests
  gallery-assets/                   # original AND generated image bytes
  gallery-history/                  # prior manifests/cover evidence
  migration/                        # activation/reconciliation receipts
  photo-links/                      # legacy Shared Album references
  photo-pending/                    # legacy linking state
  Product Photo Inbox/
    UNCONFIRMED/                    # optional manual collection area
  Shortcut Exchange/
    From Client/                    # temporary account-reference handoff
    Ready to Install/               # client-bound installer package
  shortcuts/                        # versioned client packages
  agent/
    jobs/                           # Shopify/media IDs, stages, inventory keys
    transactions/                   # logged before/after transition intents
    tmp/                            # Mac-only scratch
```

Every leaf directory gets `_keep.txt`; leave it in place. Per-SKU/revision,
archive, release and fixture directories are created when used. `agent/tmp` is
Mac-only: iCloud excludes directories named tmp, so phone startup must not
require it. Operator installers/raw references stay private outside the shared
root, apart from the client's temporary reference handoff.

A gallery manifest alone is not a photo backup. Back up `galleries`, all of
`gallery-assets` and `gallery-history` together, retaining originals, generated
images and source-bound approvals. Editing sources invalidates a generated cover;
restoring an older cover must not silently approve newer sources. Shared Albums
are optional legacy sources and are not the primary storage for new intake.

## If a file or subfolder is accidentally deleted

1. Stop both shortcuts and agent writers. Preserve the surviving root and note
   what disappeared and when. Do not create replacement product submissions or
   reset counters to make startup pass.
2. The client checks Files/iCloud.com Recently Deleted; the operator checks his
   own account too. Apple allows recovery of eligible files deleted within
   30 days, excluding permanently removed files. The owner and participant have
   different shared-folder deletion behaviour; do not assume the operator's
   empty Trash proves the owner's data is gone. See [Apple recovery](https://support.apple.com/en-qa/guide/icloud/mmae56ea1ca5/icloud)
   and [shared deletion](https://support.apple.com/en-gb/guide/icloud/mm532b789536/icloud).
3. Otherwise restore the selected backup into a **private directory outside
   iCloud**. Verify hashes, row/submission identity, gallery references/assets,
   approvals and SKU high-water marks. Compare with the surviving root before
   copying back only reviewed missing/corrected data. Keep the pre-restore copy.
4. Setup can repair empty structural directories, but cannot recover records or
   image bytes. Do not let recreated empty directories mask missing data.
5. Run register/queue checks against the restored candidate. Resolve duplicates
   or pending transactions through the helper; preserve journal metadata and
   inventory idempotency keys. Re-read Shopify for unfinished publications or
   stock changes before resuming. A rollback of files does not roll back Shopify.
6. Verify one affected product's current price, stock, cover and every original
   on both phones, then resume writers. Regenerate derived CSV/visual views.

## If the whole shared root must be replaced

Restore the full dataset, including settings, SKU starts, products, register and
archives, stock requests, log, galleries/assets/history, legacy links, agent jobs
and journals, migration evidence, inbox and exchange packages. Exclude only
recreatable scratch/lock files. Keep it inactive until reconciliation is complete.
The recovery candidate must retain the highest allocated SKU numbers; never
reintroduce an older LIVE/stock state without comparing current Shopify.

Have the client own/share the replacement root. New folders have new identifiers,
so export **fresh references on both accounts**, rebuild/sign and test both
bundles. Update the private Mac pointer only after verifying the replacement.
If the original root itself was recovered intact, verify the existing references
before deciding whether a rebuild is needed. For legacy-to-new-folder migration,
use [the stage/verify/activation procedure](build-22.md#migration-and-account-references);
its historical receipt must not be replayed over today's active data.

The current live minimum remains **22** until both phones' build-27 replacements
are confirmed. Recovery must reconcile the restored minimum with the actual
installed writers; do not silently lower it or infer a rollout from signed files.
Keep operational data, signed installers, references, backup manifests and
credentials out of this public repository. [Backup](backup.md) lists what a
recoverable snapshot must contain and what still needs deployment.
