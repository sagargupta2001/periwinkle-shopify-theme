# Build 27 material corrections for existing products

10 December 2026. The client installed build 26 and reported that Correct fabric
/ material showed “Already being listed” and exited without asking for input.
The NEW-only guard was still ahead of material editing. This was a permission
boundary in the generator, separate from build 25's blank-condition import bug.

## Behavior

Client → Fix Product → Correct fabric / material now prompts for NEW,
IN_PROGRESS, READY_TO_PUBLISH and LIVE products. Blank input clears the optional
value; Cancel writes nothing. Prices, weight and cancellation remain NEW-only.
Paused New Product categories still permit existing-product material repairs.

Both roles reread the current row after input/confirmation and save only the
material change over its latest known fields. Intervening status moves, stock,
prices, weight, listing URL and publication fields are preserved. Missing or
mismatched rows and changed submission identities stop without a save. This
reduces stale-prompt overwrites; iCloud files are not transactional locks against
a simultaneous write after the final read.

The original submission, gallery and cover are untouched. MATERIAL_CORRECTED
records the latest previous material, new value and actual actor, with the
Shopify follow-up noted. Register changes immediately; an existing Shopify
listing still needs an operator description update and title review. No Shopify
write or automatic title/material claim is made by the shortcut.

Build 25's typed string guards, build 26's retained covers on append, and shared
category controls remain included. No product, settings or numbering reset.

## Install and native acceptance

Replace the client's Client tile from **Periwinkle Operations → Shortcut Exchange
→ Ready to Install → Periwinkle - Client.shortcut**. Sagar's Client and Operator
replacements use **Periwinkle Install - Sagar**. Confirm build 27 in each menu.
Existing build-22 account-specific folder exports remain valid.

On the existing product that failed, select Fix Product → Correct fabric /
material. Verify the input appears, review/save the intended value, then reopen
Register to verify it. Confirm status, stock, prices and gallery remain intact.
Also cancel a second material edit and verify no change. Do not create a new
product for this test. Update Shopify separately if the product is listed.

Client build 26 installation is confirmed by the user; successful native
build-27 material acceptance and Sagar's installed role versions remain pending.
The shared minimum stays 22 until every phone writer is confirmed updated;
after coordinated replacement, raise it to 27. Source tests/signing cannot
establish iPhone acceptance.

Validation: 157 automated tests pass, including seven packaging checks. All three
signed action graphs match their generators and account folder references.
Canonical installers were replaced in both iCloud destinations, with build-26
predecessors backed up privately. The staging receipt confirms all 149 product
records plus settings/SKU starts unchanged and shared minimum still 22.

Validation evidence and signed-package checks are recorded in
[the test report](test-report.md#10-december-2026-client-material-corrections-for-existing-products).
Private release files and predecessor backups live under
product-ops/local/releases/build-27/ and are excluded from Git.
