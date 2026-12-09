# Build 22 phone tests and remaining cases

**Current release — 8 December 2026:** Both permanent roles are installed and
Periwinkle Operations is active. The client confirmed SAR-001 cover/original
viewing on her phone, then Sagar authorized cutover with old writers retired.
No reinstall is required. The historical Test installers below were retired;
keep their actual results. Pending rows remain pending: activation does not
claim that those cases passed. Use an isolated fixture and freshly verified
test bindings for destructive recovery/status tests; never run those cases
against real products. See [activation evidence](build-22.md).

## Historical initial test setup

Sagar tests **both roles on his own iPhone first**, using his new account-specific
folder reference. Client-account packaging and the client call follow only after
this phase passes. This is the rollout order requested on 8 December 2026.

Both signed files are named **Periwinkle - Client Test** and **Periwinkle -
Operator Test**. They use the isolated `Periwinkle Operations/testing/build-22`
tree, rather than either production register. The original register remains
active. Test records are blocked from the agent listing workflow.

## Evidence and acceptance

Test 1 was blocked at startup on Sagar's iPhone with **A required folder is
missing: tmp**. The directory exists on the Mac; `tmp` is excluded from iCloud
sync. It is helper-only scratch, not shared journal data. Test 2 removes that
phone requirement while retaining jobs/transactions and other shared-folder
checks. Its first menu includes **Test 2**. Sagar subsequently confirmed both initial
flows passed; P01–P03 are recorded below against Test 2.


The supplied reference was decoded and points to Periwinkle Operations. Both
signed Test files were decoded after signing: the account binding and complete
action graph match the generated source. Test 2 had 104 passing automated tests. Sagar reported that intake and viewing
both passed and supplied the PBS-SAR-001 details screenshot. Mac verification
found three distinct valid PNG/JPEG files and matching 100/200 prices and 500 g
category-estimate weight. P01–P03 passed on Test 2; HEIC remains untested.
Test 3 adds current photo count, an inline cover state and selective editing.
Sagar confirmed both Test 3 checks passed. Mac hashes verify Photo 1 changed,
photos 2/3 and the row were preserved, and the prior manifest/old asset remain.
Client Test 4 now places **Register** first in the Client menu; keep Operator
Test 3. All 113 automated checks pass, including read-only Client Browse/Find.
Sagar subsequently confirmed Client Test 4 Register works (P03C). Current test
installers are consolidated in **Periwinkle Current Phone Tests - Build 22**;
superseded iCloud installation packages were backed up privately and removed.

Run cases in order. Report the result of each case, including the exact message
or screenshot for a failure. The operator then checks the corresponding fixture
rows, files, manifests and history on the Mac. Record the phone observation and
the file evidence together before marking Pass. A failed case is fixed and
retested, including any affected earlier case; it does not count as a pass
because the shortcut merely opened.

| Case | Phone test | Expected result | State |
|---|---|---|---|
| P01 | Install both Test files; open each first menu | Correct Test names and build 22; startup reaches the test folder; existing live tiles remain available | Pass on Test 2; Test 1 tmp failure fixed |
| P02 | Client Test → New Product → Saree; accept suggested number; cost 100, selling 200; accept 500 g; select three distinct photos of one known piece; confirm and Finish for now | One test SKU, all three originals and a complete manifest; weight 500 g is labelled a category estimate | Pass on Test 2: PBS-SAR-001, PNG/JPEG |
| P03 | Operator Test → Register → Find a product → same Saree number | All three originals open; NEW, 100/200 prices and 500 g estimate agree | Pass on Test 2 and Test 3 count/inline-cover display |
| P03C | Client Test 4 → Register → Browse products, then Find a product → Saree 1 | Current details, Photos 3 and inline Cover Pending; all originals open; no writes | Pass: Sagar confirmed Client Register works; automated Browse/Find and no-write checks pass |
| P04 | Create a Home Furnishing test using different source photos; accept its suggested number and leave weight blank | HFR category and numbering work; no invented default; blank remains unknown | Pending |
| P05 | Client Fix Product: change HFR weight to `0.75 kg`; separately try zero, negative and text input | 750 g retained for valid entry; invalid entries stop without changing prior data | Pending |
| P06 | Correct the NEW test product's prices; inspect again; export Products to Numbers | Correct prices, weight/basis/source retained, gallery unchanged; correct CSV columns and no duplicate rows | Pending |
| P07 | Manage photos: replace one, remove one, add photos, then exercise full replacement | Unchanged originals retain paths/hashes; counts agree; old revision retained; approval resets only after Save | Replace Photo 1 passed Test 3; remove/add/full pending |
| P08 | Stop a separate intake after its row is saved but before completion; resume through Fix Product → Manage product photos | Same SKU/submission recovers; complete sources and final marker saved; no duplicate product | Pending |
| P09 | Operator starts a test product; inspect both roles; try Client price/weight correction, then Operator correction | IN_PROGRESS agrees on both views; Client directs to operator; operator correction retains other fields | Pending |
| P10 | In the fixture only, exercise link/READY/LIVE/back transitions and a stale READY rerun | Status movement works; weight/gallery preserved; first LIVE timestamp survives a redundant publish | Pending |
| P11 | Client submits stock change; tries a duplicate; Operator completes/rejects oldest requests | Duplicate is refused; intended SKU alone changes; requested order and weight retention checked | Pending |
| P12 | Queue a request for a NEW test product, then cancel that submission; Operator reviews it | Explicit Reject/Skip path; rejection archives the request without changing another product | Pending |
| P13 | Create a deliberate duplicate-photo assignment in test data; run Mac gallery audit and refresh Problems | Identical bytes are flagged across SKUs; no automatic physical identity reassignment | Pending |
| P14 | With the operator, attach a pending generated test cover, review it, then change sources | Draft label, cover/original separation, approved cover display and approval invalidation behave as intended | Pending |
| P15 | Open refreshed cover index/Problems in both roles; test filters and legacy album fallback where applicable | Snapshot date is visible; covers/status agree with its export; live details remain authoritative; no silent personal-library fallback | Pending |
| P16 | Cancel confirmations and retry; test missing settings/folder and incompatible build using a separate disposable fixture | No unintended record writes; clear recovery messages; original valid test fixture restored | Pending |

P10/P11 simulate register confirmations **inside the test namespace**. They do
not instruct the user to publish or change stock for a real Shopify product.
Use a placeholder canonical URL only in fixture data. Printer checks, if run,
need the actual B1 and roll; app launch alone is not a print result.

P13's duplicate audit currently runs on the Mac, and the cover index is an
explicitly refreshed snapshot. Those are the implemented boundaries, not claims
of automatic phone-side hashing or a live web dashboard. Historical SAR/MIN
identity blocks still require the client's physical confirmation.

## Next cases after the Client Register phone pass

Sagar has since deleted both Test tiles and requested permanent role names.
Install the new **Periwinkle - Client** and **Periwinkle - Operator** from his
private **Periwinkle Install - Sagar** folder. These reference the real staged
root, not the sample fixture. First check Register against a known real SKU,
then Operator → Work on Product → View or manage product photos → Manage
product photos to prepare that existing piece's complete source set. This new
staging-mode path is covered by automated checks but awaits first phone use.
It cannot create submissions or alter product prices/stock/status. Prior test
passes remain evidence for their recorded cases, not the whole production release.

Further destructive/transition matrix cases still belong in the isolated Test
fixture; rebuild a private Test copy when those remaining cases are run. Continue remove/add/full replacement and the remaining
matrix. The previous replace-one test changed Photo 1, not Photo 2;
the evidence records the actual selection. Original submission identity/values
agree; byte equality is not claimed because its original file hash was not saved.

## Following the operator phone pass

Resolve every failure and known functional gap in the agreed scope on Sagar's
phone before preparing the client installer. The later client call supplies her
new folder reference and verifies her account's installation, Photos/Files
permissions and actual two-account sync. A pass on Sagar's phone does not assert
those separate client-account results. Refresh/reverify the staged production
copy before the coordinated final cutover.
