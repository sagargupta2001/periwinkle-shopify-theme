# Build 26 preserve covers when adding reference photos

**Superseded by [build 27](build-27.md):** Client material correction now works
for started/LIVE products too. NEW-only material instructions below describe
the earlier release. Use build 27 for installation and acceptance.

10 December 2026. Add photos now retains the current cover reference instead of
clearing it. A new dimensions/detail photo should improve the source gallery
without removing the familiar product cover.

## Behavior

- Add photos keeps the original source order, copies only added files and
  preserves the cover path/hash/Shopify media ID. The prior manifest is archived.
- The source revision changes and generated-image approval resets to pending.
  The retained cover is labelled **Previous cover · source review pending**,
  displayed before all originals, and does not trigger the Draft image alert.
- Replacing/removing a photo or replacing the whole gallery still clears the
  cover and requires review, because the defining source may have changed.
- A fresh generated-image review or verified current Shopify-cover link returns
  the cover to current status. Old source-bound approval cannot publish revised
  images. No Shopify image, stock, price or publication changes are automatic.
- The Mac Gallery helper follows the same append policy; the visual Register
  uses the same retained-cover label. Old manifests remain readable.

The miniature imagery guidance already uses supplied dimensions for relative
scale. Added dimension references must be inspected with the other originals;
use legible axes/units and leave ambiguous measurements unresolved.

## MIN-023 repair

The gallery history confirms its previous approved cover was linked on
8 December. The client appended a dimensions photo on 10 December at 13:09,
which the older shortcut saved with cover null. The current LIVE Shopify hero
was read back, compared with both sources and relinked using the verified-cover
helper. Both original hashes, price, stock and publication fields were retained.
An 80-LIVE-product manifest check found no other missing cover links. No Shopify
writes were needed. Private proof is under product-ops/local/cover-repairs/pbs-min-023-20261210/.

## Install and retest

Build 26 includes build 25's material/status-condition fix and build 24's category
controls. Replace Client from **Periwinkle Operations → Shortcut Exchange →
Ready to Install**, and Sagar's Client/Operator from **Periwinkle Install - Sagar**.
Use build 26 rather than installing build 25 separately. Confirm build 26 in
each first menu.

On a controlled product with an existing cover, add a legitimate detail photo.
Verify the same cover opens first, the source count increases, all old photos
remain and the status says source review pending. Check NEW material correction
too if its build-25 retest is still pending. Automated tests and signed graph
verification do not establish native iPhone acceptance.

No production gallery is modified to exercise these tests. Existing source
replacement/removal safeguards and category permissions remain unchanged.
Keep the shared minimum until all installed writers are confirmed updated;
after coordinated replacement the current minimum should become 26.

Validation: the full 154-test suite and seven packaging checks pass. Regression
cases cover append retention under both phone roles, cover-first viewing without
the Draft image alert, absent covers, unchanged source bytes/order, stale-review
rejection and returning to current status after a fresh review.
