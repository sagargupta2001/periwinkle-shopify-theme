# Shared shortcut handoff and product photo migration

8 December 2026. The client cannot send the folder-reference shortcut directly.
Use the client-owned **Periwinkle Operations** shared folder for both directions.

**Active since 8 December 2026, 21:17 IST.** The client confirmed SAR-001 cover
and original viewing on her phone; Sagar confirmed old writers retired and
authorized activation. All installed build-22 menus are available without
reinstalling. The old folder is a retired archive. No Shopify data changed.

## Client account reference

On the client's own iPhone, create a shortcut with one **Get Contents of Folder**
action selecting the shared **Periwinkle Operations** folder. Export/save the
actual `.shortcut` file as:

`Shortcut Exchange/From Client/Client Folder Reference.shortcut`

The operator's saved reference cannot substitute for her account reference.
The client saved `Get Contents of Folder.shortcut` in **From Client** on
8 December 2026. It contains exactly one Get Contents of Folder action selecting
**Periwinkle Operations**. Its binding differs from Sagar's operator reference.
The exact export is retained privately as
`product-ops/local/client-folderref-build-22.shortcut`; do not substitute Sagar's
Client-role installer for her separately bound copy.

Her permanent Client installer is Apple-signed and verified under
`product-ops/local/releases/build-22/client-account-release/`, for handoff at
**Shortcut Exchange → Ready to Install → Periwinkle - Client.shortcut**.
Its complete decoded graph matches the current Client builder (3,678 actions),
and its embedded reference matches her exact export rather than Sagar's binding.
The install README names that exact location and explains the current phase;
the shared package contains only Client, README and the hash manifest.
Keep operator-bound files private.

The client installed her separately bound shortcut and confirmed **Client →
Register → Find a product → Saree → 1** opens the lavender model cover and its
original. The shared README now describes active use. Keep that signed file for
reinstallation; the switch did not change its bytes.

## Current operator status

Sagar's permanent **Periwinkle - Client** and **Periwinkle - Operator** use his
own account reference. Both roles and the Mac helpers now use the active
149-record Periwinkle Operations root. Client offers Register, New Product,
Update Stock, Fix Product and Print Product Label. Operator then offered Register,
Work on Product, Publish Products and Process Stock Requests; [build 32](operator-three-actions.md)
replaces these with three lookup and photo actions. Product actions
are enabled; remaining functional device cases stay in the phone-test matrix.

The final cutover privately backed up 1,643 source files and preserved 102
prepared files. All 22 galleries, 30 originals and seven covers passed hash
checks. The old folder is marked retired, and helper writes there are rejected.
Do not manually edit root settings or delete the Mac activation pointer.

## Collect originals for existing products


The [live product photo migration checklist](https://chatgpt.com/space/page_96d0ddb8ce4c8191bd57b4bd64fee97c)
records the **53** LIVE SKUs at migration, verified ACTIVE and published on Shopify
Online Store on 8 December 2026: SAR 7, SKZ 5, DUP 5, JEW 5, HOM 5 and MIN 26.
Each exact-SKU folder is already created directly inside **Product Photo Inbox**.
The dated `LIVE PRODUCTS CHECKLIST.txt` in that inbox lists product names/links;
the Page has separate Uploaded and Linked checks. **All 53 LIVE products now have saved Drive galleries and current Shopify
covers**: seven sarees, five each of Salwar Kameez, Dupatta, Jewellery and Home
Decor, and 26 miniatures. Their 62 originals are preserved. The final miniature
batch passed source/hash/count and exact-SKU/featured-media checks at 23:19 IST
on 8 December. The live-photo checklist is complete; separate historical
identity blocks and draft holds remain unresolved. The client-phone demo SAR-067
was removed at Sagar's request, including its images; 149 real records remain. The private catalogue/folder receipt is
`product-ops/local/releases/build-22/live-product-photo-migration/catalogue-and-folders.json`.

In Files, open **Periwinkle Operations → Product Photo Inbox → existing SKU**,
for example `PBS-SAR-001`, and save the complete
original photo set for that physical piece there. Include its physical SKU label
where available. Keep different pieces separate. Put uncertain identities in
`UNCONFIRMED` and explain the issue rather than guessing an SKU.

The inbox is optional now that Operator can prepare a gallery directly. Uploading
to the inbox does not create a gallery manifest or
link Register automatically. Review each complete set against its physical
identity/current row before importing with gallery_ops; retain the old originals,
history and existing identity blocks. Do not resubmit the product, change its
status/price/stock or replace its Shopify media to collect photos. Source changes
invalidate generated-image approval once actually committed to the gallery.

### Reuse an existing live Shopify cover

For a migrated LIVE product, `gallery_ops.py existing-cover`
can copy its current Shopify featured image into durable storage. Supply a fresh
row/gallery hash, the actual Shopify product read (`--shopify-product`), one
downloaded cover file and the user's link request (`--wording`). The helper checks
the exact SKU, current LIVE URL, ACTIVE product and READY featured-media ID, then
archives the verification read and source hashes. Preserve the file's actual
format; a Shopify CDN URL ending in PNG can return JPEG bytes.

Approval has scope `existing_shopify_cover`, so the installed viewer can show
**Approved hero** while fresh generated-gallery publication remains blocked.
This is approval to reuse the current live cover, not a new generation review.
Source changes clear the cover and require review again. Preparation
reconciliation validates the archived verification and cover/source hashes before
retaining the attachment. No shortcut rebuild is needed for this metadata link.

On 8 December 2026, PBS-SAR-001's first real Operator migration saved one readable
2268 × 4032 JPEG. Its row, original submission and album-link bytes match the
legacy root. Its existing featured media `30353183801367` was linked as a durable
cover, with the original preserved. The generated viewer execution shows cover
first, then one source, **Photos 1 / Cover Approved hero**. The user's cover-first
phone test passed on the client's own phone before cutover. Evidence is stored privately in
`product-ops/local/releases/build-22/live-product-photo-migration/pbs-sar-001/`.

## Historical preparation and refresh procedure

The following procedure was completed before activation. Do not refresh the
active root from the retired archive. The shared activation receipt and private
cutover evidence supersede the staged snapshot for current mode checks.

The handoff folders were intentional target-only content. Their initial file
hashes and paths are recorded privately in
`product-ops/local/releases/build-22/shared-handoff-preparation.json`.
Use the explicit reconciliation command before refreshing/activating:

```bash
python3 product-ops/build/migrate_operations.py reconcile-preparation \
  --receipt "/path/to/Periwinkle Operations/migration/snapshot.json" \
  --backup "product-ops/local/migrations/unique-preparation-backup"
```

It preserves a private copy of the prior receipt and changed handoff/photo files,
rejects product-row drift and altered immutable assets/history, and checks each
prepared SKU against the original current submission. Only explicit old-client
installer removals absent from both roots are accepted. Refresh preserves the
prepared gallery files; source gallery changes on the same paths require manual
reconciliation. Activation still requires a fresh verified receipt, actual account
checks and old-writer retirement. Do not delete inbox files to pass verification.
