# Legacy archived catalogue removal

The user authorized permanent removal of the 552 obsolete archived listings
with unreliable SKUs, watermarked images and no dependable physical-product
mapping. All 552 were exported, checked and deleted by Shopify product ID.

Before deletion, none of their IDs or handles overlapped the current Register's
82 linked listings. Each batch reread status and last-update time before deletion.
All 23 batches returned matching deleted IDs without user errors.

Final Shopify counts: **82 total, 80 ACTIVE, 2 DRAFT, 0 ARCHIVED**. The remaining
82 product snapshots match the pre-deletion snapshots, including listed variant
and media details. SAR-004/005 remain drafts. All 149 Register records and gallery
cover links are unchanged. No SKU numbering was reset or product processing run.

Private evidence is excluded from Git under
`product-ops/local/legacy-cleanup-20261211/`: the selection, pre-deletion product
export, Register snapshot, batch intents/results and final verification receipt.
The export contains descriptions, variants and all 1,427 media references; it
does not contain image binaries or constitute a complete Shopify restore backup.
Shopify product deletion is irreversible. Keep the audit export for historical
SKU/ID reference rather than importing these inaccurate listings again.

Future product work uses the current Register and exact Shopify product IDs.
Historical references to the archived legacy listings in older audits describe
the state before this cleanup; those listings no longer exist in Shopify.
