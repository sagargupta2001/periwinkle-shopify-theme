# Build 23 optional fabric and material

**Superseded by [build 27](build-27.md):** Client material correction now works
for started/LIVE products too. NEW-only material instructions below describe
the earlier release. Use build 27 for installation and acceptance.

**Installer superseded by [build 24](build-24.md):** the next replacement includes
these material changes plus category intake controls. Use build 24 for both
accounts and follow its minimum-build/phone acceptance instructions. Evidence
below remains historical; its material acceptance cases still apply.

9 December 2026. Build 23 adds optional `material` text to submissions and current
Register rows. Build 22 remains the installed predecessor until both phones'
same-name shortcuts are replaced. The shared folder stays active; existing
records, galleries, covers, SKU numbering and Shopify listings need no reset.
Missing historic material remains unknown.

## Entry and correction

Client → New Product asks **Fabric / material (optional)** after weight and
before photos. Enter known composition (cotton, silk-cotton blend, wood, metal,
etc.); leave blank if unknown. Include percentages only if known. Confirmation
and the copied caption show it. Quotes, commas and backslashes are encoded
safely. Both Register viewers show supplied material or Not provided. Products
CSV/Numbers exports include Material; the refreshed cover index searches it.
Stock, status, price and weight writers preserve it.

Client → Fix Product → Correct fabric / material can correct or clear a NEW
product after confirmation. After work starts, use Operator → Work on Product →
Correct fabric / material. Corrections are logged and retain photos, prices,
stock and publication state. They do not update Shopify. The current row is
authoritative; the submission retains original intake values.

## Listing rules

Read current `row.material`. When supplied, include its wording in a labelled,
HTML-escaped description line; use it naturally in the title when useful.
Do not infer composition from photos or invent blend percentages, purity,
certification, nickel-free or hypoallergenic claims. Preserve uncertainty and
component/coating distinctions; clarify conflicts. This field does not establish
allergy suitability. Blank values add no material claim and do not block intake.
Publication receipts with supplied material need the actual final Shopify
`descriptionHtml`; the helper rejects a missing/stale disclosure. Retain existing
handles/URLs and unrelated listings when making an authorized correction.

## Installation and rollout

- Sagar: private **iCloud Drive → Periwinkle Install - Sagar**; replace both
  **Periwinkle - Client** and **Periwinkle - Operator**.
- Client: shared **Periwinkle Operations → Shortcut Exchange → Ready to Install**;
  replace **Periwinkle - Client** only, using her own bound copy.

Replace every writer with build 23 before material entry begins: build-22 row
rewrites omit the new field. Once both phones' installations are confirmed,
raise shared `settings.json.minimumShortcutBuild` to **23** to stop stale writers.
It remains 22 during installer preparation so working phones are not locked out.
Signed build-22 predecessors and package backups stay private. No new folder
references are needed while the shared folder is unchanged.

Phone acceptance is still required: supplied and blank intake; Register viewing;
NEW correction/clearing; operator correction after work starts; CSV and retention
through stock/status changes in an isolated fixture. Check existing covers/photos
on each phone. Do not count unrun cases as passes.

## Verification

The full suite passes **138 checks**, including ten material-specific execution
and filesystem tests. Seven packaging checks also pass after the README update.
Signed graphs, bindings and staged hashes are checked before handoff. Private
receipts live under `product-ops/local/releases/build-23/`; actual installation
and device cases remain pending until reported. No Shopify products were changed
to implement this field.
