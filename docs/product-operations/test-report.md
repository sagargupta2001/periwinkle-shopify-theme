# Test report

## 11 December 2026 product imagery and material PR checkpoint

The full `product-ops/build` unittest suite passes **157 tests**, including the
build-27 material correction, stale-record and packaging scenarios. The local
Python environment initially lacked PDF test dependencies; after installing
`pypdf` and `reportlab` in a temporary folder, the complete suite passed. No
dependency or generated artifact was added to the repository.

The add-products skill validator passes. All **142** relative local links in
changed/new Markdown resolve, the miniature tracker has a valid COMPLETE record
with image hash/media ID/verification time, and `git diff --check` passes.

Separate operational evidence verifies MIN-023's approved size guide third with
the original hero retained, and all SKZ-001–005 galleries with exactly five READY
images in approved order and matching durable iCloud covers. Original sources,
old assets and history are retained. These live corrections were already applied;
the PR records their guidance/outcomes and does not rerun store mutations. Private
audits stay under ignored `product-ops/local/`. Build-27 native phone acceptance
remains pending; the shared minimum stays 22. Newer unrelated SKZ source read
timeouts remain reported rather than counted as successful source inspections.

## 10 December 2026 Client material corrections for existing products

The user confirmed Client build 26 installed. Its material action then showed
Already being listed and exited on an existing product: the NEW-only guard was
still before the material prompt. Build 27 moves material correction ahead of
that guard while keeping Client prices/weight/cancellation NEW-only.

The full 157-test suite passes. Tests cover Client corrections across all current
statuses, Operator LIVE correction, cancellation without writes, escaped/blank
material, and current-row rereading after the confirmation prompt. Simulated
stock/price/weight/listing changes and a NEW-to-LIVE move are retained under both
roles; a changed submission identity stops with no save. Audit events record the
latest prior material and actor. Intake submissions/photos are not rewritten.
All three signed action graphs and account references were verified against the
generators. Canonical iCloud installers were replaced with verified copies and
build-26 predecessors backed up privately. The staging receipt confirms all
149 product records and settings/SKU starts unchanged, shared minimum still 22.
No production material correction or Shopify write was performed. Shopify copy
remains a separate operator task. Native build-27 acceptance is still pending;
see [build 27](build-27.md). Source/signing checks do not prove iPhone behavior.
Earlier test sections retain their historical rollout status.

## 10 December 2026 retain covers when appending photos

Build 26 passes 154 tests and seven packaging checks. Both phone-role append
flows preserve the previous cover reference and originals, reset source-bound
approval, show the retained cover first without the Draft image alert, and leave
Register/submission fields unchanged. The Mac helper preserves the same cover,
rejects reuse of the superseded review and returns to current cover status after
fresh approval. Replace/remove behavior still resets the cover.

MIN-023's previous manifest proved the cover was linked on 8 December; the
13:09 dimensions-photo append on 10 December cleared it in the older writer.
The actual current LIVE Shopify hero was verified and relinked; both source
hashes and all row fields were retained. The refreshed visual Register has
149 products and 69 existing problem/hold entries; all 80 LIVE manifests have
cover links. No Shopify writes occurred. Native build-26 phone retest is pending.

## 10 December 2026 material status-guard import fix

The client supplied a screenshot of Fix Product's `rowStatus is not NEW` If
with an empty comparison and a required-parameter error. Build 25 forces named
string predicates through Text while preserving file-presence/numeric types.
The prior dictionary-only structural check missed named-variable inference.
The full 151-test suite and seven packaging checks pass. Three signed graphs
were decoded and matched against source, including typed string inputs and
correct account bindings; staged hashes match. Build-24 predecessor installers
were backed up privately, and the current Client/private role installer files
were replaced with build 25. All 149 Register records, settings and SKU starts
were unchanged; no Shopify writes occurred. Native iPhone import/material
retest remains pending. Proof: `product-ops/local/releases/build-25/verification-receipt.json`.

## 10 December 2026 category intake controls

Client installation was subsequently reported. PBS-SKZ-006 appeared as a NEW
dummy with one Drive original, 750 g category estimate and material Silk.
On explicit request, its six files (row/submission/manifest/history, original
and submission log) were privately backed up and removed from the shared folder;
one removal audit event remains. All other 149 rows, five real SKZ snapshots,
settings and SKU starts were verified unchanged. No Shopify listing was linked
or modified. Private receipt:
`product-ops/local/dummy-removals/pbs-skz-006-20261210-125653/verification-receipt.json`.
Category pause tests and operator-phone installation have not been reported;
minimum build remains 22 pending every writer's confirmation.

Build 24 passes the full 149-test suite using the bundled Python runtime and
seven packaging checks after the README update. Five category tests execute
SAR/MIN/RED blocks before numbering/photos/writes, all five enabled-category
intakes, changed shared permissions on the same compiled shortcut, fail-closed
missing/invalid settings and existing-product lookup. Existing role-bundle
equivalence checks cover the packaged operation graph.

Three Apple-signed account-bound installers were decoded and compared with
their generated graphs; bindings/hashes match. Build-23 installer predecessors
were backed up privately and replaced in the current install locations with
build 24. Shared settings now carry the requested category policy; all 1,037
existing product/Register/gallery/job metadata files were unchanged. Minimum
build remains 22. No Shopify writes occurred. Actual phone installation and
category/material acceptance are pending: older installed shortcuts still
ignore the category policy. See [build 24](build-24.md) and private receipt
`product-ops/local/releases/build-24/verification-receipt.json`.

## 9 December 2026 PR checkpoint

The bundled Python runtime ran the complete `product-ops/build` unittest suite:
**139 tests passed**. After extending setup, both folder-setup tests passed again,
including schema/root/staging/HFR checks, inbox/exchange/gallery directories and
preservation of existing originals, gallery history and client-reference files.
Local documentation file links and `git diff --check` pass. These checks do not
establish phone installation, physical printing or a real backup restore.

MIN-031 and MIN-032 each received explicit approval of their exact final image
pair, then fresh Shopify reads verified ACTIVE, Online Store publication, prices,
variant/inventory settings, READY media and featured heroes. Register transitions
recorded LIVE and the matching approved covers; source originals are retained.
No next miniature was claimed while preparing this PR at Sagar's request.

The current [recovery guide](recovery.md) documents client-owned setup and image-
complete restore. The [backup plan](backup.md) is proposed: no scheduler, new
remote repository or restore drill has been deployed/performed. Build 23 remains
signed/prepared, with both-phone material installation/acceptance pending; the
active root's minimum stays 22.

## Drive-native product processing skill

9 December 2026. The skill's opening, source retrieval, resume and advancement
now use complete verified Drive galleries by default. Ordinary listing review
requires final generated-image approval, without pasted photos or preview/link
handoff. A missing/unusable or ambiguous gallery remains an explicit exception;
existing identity holds are not cleared. Cloud-only files are downloaded before
asking for sources, and temporary cleanup is recovered from durable originals.

`gallery_ops.py inspect` now returns ordered absolute `sourceFiles` for original
assets only, alongside source hashes/revision. A new fixture test verifies order,
readable hashes and exclusion of generated covers. All **35 gallery/migration
checks pass**. A read-only PBS-SAR-001 inspection resolves its current original
from Drive and excludes the approved cover. No generation, processing transition,
product write, shortcut rebuild or Shopify mutation was performed for this skill
update. Build-23 material phone installation remains separately pending.

## Build 23 optional material implemented and signed

9 December 2026. New Product captures optional fabric/material after weight and
stores it in submission/current rows, confirmation and copied caption. Register,
CSV and the searchable index display it. Client NEW/operator any-status corrections
support confirmation, cancellation and clearing, with valid JSON audit events.
All row writers retain supplied values; missing legacy material stays unknown.
The add-products skill requires a labelled description disclosure when supplied,
uses material in titles when useful and avoids inferred composition/allergy claims.
Publication rejects a missing/stale material in actual `descriptionHtml`.

The full suite passes **138 checks** (128 prior plus ten material tests). Tests
execute supplied/blank intake, quoted/backslash text, serializer preservation,
client/operator correction boundaries, clearing/cancellation, view/CSV and
publication transitions. Seven packaging checks separately pass after README
changes. All actions use previously phone-tested identifiers; the new field flow
itself remains pending phone acceptance.

Both Sagar files (Client 3,839 actions; Operator 4,830) and the client-account
Client (3,839) are Apple-signed. Their complete decoded graphs match source and
their distinct account bindings match the retained references. Current iCloud
installer packages were backed up privately, then replaced with verified build-23
copies. All **866 baseline product/register/gallery/album/stock JSON files** and
shared settings remain byte-identical; 149 records and 53 cover links remain.
The visual index alone was refreshed to show/search optional material.

No Shopify writes or record backfill/reset occurred. Shared minimum build remains
22 while phone installation is pending. Both phones must replace all writers
before material use, then minimum build 23 can block stale serializers. See
[build 23](build-23.md). Private proof:
`product-ops/local/releases/build-23/verification-receipt.json`.

## All 53 live product galleries and covers migrated

8 December 2026, 23:19 IST. The user completed all 26 LIVE miniature photo saves.
Each manifest has one original, complete expected/saved counts and the current
SKU/submission identity. All originals hydrated, hashed and decoded; comparison
sheets were inspected against the current Shopify heroes. Fresh Shopify reads
matched all 26 exact single-variant SKUs, LIVE row URLs, ACTIVE products and READY
featured-media IDs. Their 26 existing covers were attached using scoped approval.
Source hashes, paths and asset IDs stayed unchanged, as did every business record.
The complete source audit found no identical-byte assignment across live galleries.

All **53 LIVE products now have verified Drive galleries and Shopify covers**,
with **62 originals preserved**. The refreshed cover index has 53 approved covers;
149 register products remain with no reader problems. Eight existing identity
blocks/draft holds remain unchanged and are outside this LIVE migration. This
is completion of the live-photo checklist, not a claim of a full device-matrix
pass. No Shopify mutations, publication changes or installer changes.
Private evidence: `product-ops/local/releases/build-22/live-product-photo-migration/miniature-covers-20261208-231833/verification-receipt.json` and comparison sheets.

## Five Home Decor galleries and covers verified

8 December 2026, 22:28 IST. At the user's request, PBS-HOM-001–005 received their
current Shopify featured covers. Fresh reads matched the exact single variant
SKU, LIVE row URL, ACTIVE product and READY featured-media ID. All five covers
were downloaded, decoded, inspected and attached using scoped existing-cover
approval. Six original files (two for HOM-001, one each for HOM-002–005) retained
their hashes, paths and asset IDs. All business records stayed byte-identical;
149 products remain, with no reader problems. The refreshed index has 27 linked
galleries, 36 originals and 27 approved covers. No Shopify mutations or installer
changes. The checklist records 27 of 53 complete, with 26 miniatures remaining.
Private evidence: `product-ops/local/releases/build-22/live-product-photo-migration/home-covers-20261208-222731/verification-receipt.json`.

## Completed-product covers linked and phone demo removed

8 December 2026, 21:55 IST. The live-photo Page had 22 products checked Uploaded
and Linked: seven sarees and five each of SKZ, DUP and JEW. Fresh Shopify reads
matched each exact SKU, current LIVE URL, ACTIVE product and READY featured-media
ID. Fifteen missing covers were downloaded, format-checked and attached with
scoped existing-Shopify-cover approval; the seven matching saree covers and
manifests were retained. All 30 original hashes/paths and all real product rows,
prices, stock, submissions and legacy links stayed unchanged. The refreshed
149-row cover index has 22 approved covers; its eight existing holds remain.
No Shopify mutations or shortcut rebuilds were needed.

At the user's explicit request, PBS-SAR-067 was removed: the 100/200 NEW demo
submitted at 21:25:50, with no Shopify URL or matching Shopify listing. Its row,
submission, gallery, gallery history, four stored image versions (three current
sources plus the replaced original) and two demo activity entries were removed
from the shared folder; one deletion audit event remains. All image bytes and
available records were privately backed up. Three cloud-only history JSON files
could not be read; their paths/sizes/flags are recorded in the private removal
plan. No unrelated record was removed or modified. The register is back to 149
products with zero reader problems.

Evidence: `product-ops/local/releases/build-22/live-product-photo-migration/completed-covers-20261208-215108/verification-receipt.json`, `demo-removal-plan.json` and
`removed-demo-backup/` (private). The Page checkbox states were preserved.

## Production folder switch completed

8 December 2026, 21:17 IST. The user confirmed the client installed her own-account
Client role and viewed PBS-SAR-001's cover and original on her phone. He then
explicitly confirmed old writers stopped/retired and authorized the switch.
Cutover `04f3cd3395b64f52a60b1d8608c68c09` completed with a private 1,643-file source backup
and preparation backup. All 149 records compare equal, with zero reader problems
or pending stock requests; 102 prepared files and 22 galleries/30 originals/seven
covers retained their hashes. Mac default root resolves to Periwinkle Operations;
its writer lock accepts active mode and the retired root rejects writes.

All three installed signed files retain their exact hashes. Only installer
instructions were refreshed for active use; no reinstall or Shopify mutation.
The earlier full suite passed 127 checks; the updated packaging suite passes
seven checks, including active versus staged instructions. Remaining functional
phone cases are still pending in [the matrix](build-22-phone-tests.md).
Evidence: `product-ops/local/migrations/build-22-cutover-20261208-211117/activation-receipt.json` and `post-activation-check.json`;
shared `migration/activation.json`. Sections below retain their historical
pre-activation scope and counts.

## Client account installer prepared from her shared-folder export

8 December 2026. The client saved `Get Contents of Folder.shortcut` in
`Shortcut Exchange/From Client`. Its single action selects Periwinkle Operations;
the binding is distinct from Sagar's. The exact signed export was copied privately
as `client-folderref-build-22.shortcut` and retained with its hash receipt.

The permanent Client role was built and Apple-signed using that client reference.
The complete decoded 3,678-action graph matches source and contains no fixture
redirection. Its menu is Register, New Product, Update Stock, Fix Product and
Print Product Label. The client-only installer is staged at
**Periwinkle Operations → Shortcut Exchange → Ready to Install**, with README
and a verified hash manifest. No operator-account installer is in that package.

All **127 automated checks pass**, including the actual handoff breadcrumb and
first-client-check instructions. Install/replace on her own phone, then use
Register → Find a product → Saree → 1 to verify the existing model cover and
one source photo. Her actual phone result is pending. The new root remains
staging; installing does not activate it or enable New Product/stock/correction
writers. The same file supports those actions after coordinated cutover. No
product/gallery data, Shopify state or active Mac root was changed for packaging.

## Seven live saree galleries and covers migrated

8 December 2026. Sagar completed Operator photo preparation for all seven live
sarees: PBS-SAR-001/002/003/006/007/008/010. All manifests are complete and match
their original submissions; all JPEGs decode, and duplicate-owner checks pass.
Original counts are **1, 1, 1, 2, 2, 4, 4**, respectively: **15 originals**.

Fresh Shopify reads verified the exact ACTIVE products, SKUs and READY featured
media. SAR-001's correct existing cover was retained; the other six current
featured covers were copied and linked using scoped existing-cover approval.
Every gallery's source paths and hashes are unchanged. All seven LIVE rows,
submission markers and Shared Album links remain byte-identical to the old root.
Saved-manifest viewer execution confirms Approved hero first, then the correct
original count for each SKU. No Shopify mutation, activation or installer change
was performed. The checklist is **7 of 53 uploaded and linked**; phone cover
checks remain unconfirmed. Detailed before/after and preservation receipts are
stored under ignored `live-product-photo-migration/saree-covers-20261208-181801/`.

## First real Operator migration and existing Shopify cover

8 December 2026. Sagar completed the permanent Operator flow for PBS-SAR-001.
Its complete manifest has one readable JPEG, 2268 × 4032, with matching SKU and
original submission identity. Current LIVE row, submission marker and Shared
Album link remain byte-identical to the original root. The source visually
matches the lavender body with black-outlined pink motifs in the current cover.

The actual Shopify read verified ACTIVE product `9101775437847`, exact variant
SKU, and READY featured image `30353183801367`. Its CDN response is JPEG despite
the PNG URL suffix; bytes were preserved with the correct extension. The cover
was saved durably, its verification/source hashes archived, and the previous
manifest retained. `existing_shopify_cover` approval is limited to reusing this
live cover; it cannot authorize a new generated-gallery publication. Staged Mac
gallery preparation is explicit; other writer locks remain active-only.

The exact saved manifest executes through the existing viewer with the cover
first and the original second, no writes, **Photos 1 / Cover Approved hero**.
Phone confirmation of that cover flow is pending; no installer change is needed.
The full suite has **126 passing tests**, including stale/wrong-SKU rejection,
unchanged business/album records, scoped publication rejection, source-edit
invalidation and retaining a verified cover across preparation reconciliation
and migration refresh. No Shopify mutation was performed.

## Permanent Sagar role shortcuts and staged photo preparation

8 December 2026. Sagar deleted the Test app tiles and requested permanent Client
and Operator shortcuts. The normal-name bundles now browse the real staged root;
Operator's photo-management branch can prepare source galleries there. Other
writers and register exports require active mode. Staged gallery saves write no
register rows, submission markers or production activity entries. No Shopify
change or migration activation was performed.

The explicit preparation-reconciliation command backs up the prior receipt and
changed handoff/gallery files, validates source submission identity and counts/
paths/hashes, rejects other record changes and altered immutable assets, and
accepts only explicit old-client installer deletions absent from both roots.
Refresh preserves reconciled galleries, including a prepared manifest replacing
an unchanged legacy source manifest. Source-gallery conflicts stop for review.
The old root remains authoritative until the actual account checks and cutover.

Automated coverage includes first-gallery saving and replace-one in staging,
unchanged current records, refused price/weight/status/stock/new-submission and
export writes, Client Register reads, preparation preservation across refresh,
changed-submission rejection, row tampering rejection and immutable-file rejection.
Full suite: **122 tests pass**. Signed workflow graphs/account bindings and copied
file hashes are checked for the permanent release. Staged preparation itself
still needs its first phone use; earlier phone passes cover the Test flows.

## Client Register phone pass and installer cleanup

8 December 2026. Sagar confirmed Client Test 4 Register works (P03C).
Other pending cases retain their individual states in the phone checklist.
At his request, six superseded private iCloud installation directories and the
old client-build-20 package in both operations roots were removed after all
28 files were copied and hash-verified in the ignored local archive
`product-ops/local/releases/build-22/icloud-installer-cleanup-2026-12-08`.
Current Client Test 4 and Operator Test 3 exports are consolidated in the private
iCloud folder **Periwinkle Current Phone Tests - Build 22**. Installed Shortcuts
app tiles were not changed by this exported-file cleanup. Product data, source
images, gallery history and folder references were retained. Refresh/reverify
the staged production copy before cutover, including these installer removals.

The remaining account-reference input is a one-action Get Contents of Folder
shortcut exported on the client's own iPhone, selecting the shared Periwinkle
Operations folder. Sagar's binding cannot replace hers. Outstanding phone cases,
client installation/permissions/two-account sync and coordinated migration
activation still precede production release.

## Test 3 phone pass and Client Test 4 Register

8 December 2026. Sagar confirmed both Test 3 checks passed: count/inline cover
display and replacing one source photo. The current PBS-SAR-001 gallery revision
is `20261208165932911`, with three sources. Photo 1 changed; photos 2/3 retain
their exact paths and byte hashes. The register row is byte-identical to the
Test 2 baseline. The prior manifest is archived byte-identically, and the old
Photo 1 remains. Original submission identity/values agree; its byte equality
cannot be established without a prior file hash. Cover is null and image approval
pending after the change. The private receipt is
`operator-phone-evidence/test-3-display-replace-one.json`.

Client Test 4 renames Product Gallery to **Register**, puts it first in the
Client menu, and retains Browse/Find plus cover/Problems snapshots. Browse/Find
read current details and sources without record writes. Two execution tests cover
these routes; **113 automated tests pass**. Operator Test 3 remains suitable.
The user reports faster image loading than Shared Albums; no timings were measured.
Client Register phone verification, remove/add/full replacement, remaining matrix
and later client-account installation/sync are pending.

## Test 2 initial phone pass and Test 3 photo management

Sagar confirmed both initial phone tests passed and all three images appeared.
The supplied screenshot shows PBS-SAR-001, NEW/IN_STOCK, cost 100, selling 200
and 500 g category estimate, submitted 8 December 2026 at 16:16:45 India time.
Mac inspection confirms the complete manifest (expected/saved 3), three distinct
valid PNG/JPEG files and matching row/submission. P01–P03 passed on Test 2.
The private evidence receipt retains the original file hashes for later comparison.
HEIC, further workflow cases and client-account sync are not established by this.

Test 3 adds current photo count and inline cover status in product details,
removes the absent-cover popup, and adds replace-one/remove-one/add operations.
Unchanged source paths/hashes are retained and only new files are copied; prior
manifests/assets survive, cancelled edits keep approval, and committed source
changes reset cover approval. Revision/submission checks reject stale commits.
All 111 automated tests pass, including replacement under both roles, add/remove,
last-photo pending state, cancellation, concurrent revision changes, retained
submission/history and accurate displayed counts. At packaging those phone behaviours
were pending; the later Test 3 results are recorded above. Shared Albums are optional copies for new intake;
Drive is authoritative, and legacy albums/links remain available.


## Build 22 Test 2 startup correction

Sagar reported **A required folder is missing: tmp** during Test 1 startup.
Mac inspection confirmed agent/tmp exists with its placeholder. Folders named
`tmp` are excluded from iCloud sync, and the phone workflows never use this
helper scratch directory. Requiring it in phone preflight was incorrect.

Test 2 removes only that phone requirement and adds Test 2 to the role menus.
Both corrected Test 2 files are Apple-signed and their decoded action graphs
and account binding match source; copied hashes are verified in the private
Test 2 iCloud installation folder. The regression runs startup with no tmp directory, then proves missing shared
jobs/transactions still stops the flow. All **104 automated tests pass**;
`git diff --check` passes. P01 was Retest required at packaging time; the later Test 2 phone pass is
recorded above. The original package checks alone did not establish that pass.

Reference: [iCloud filename exclusion behaviour](https://www.idownloadblog.com/2019/08/06/icloud-drive-file-folder-name-exclusion-list/).


## Build 22 operator phone package 8 December 2026

Sagar supplied a one-action Get Contents of Folder export pointing to Periwinkle
Operations. Both Client Test and Operator Test were built and Apple-signed with
that operator-account binding. Decoded signed action graphs and binding match
the generated source exactly. All writes target the isolated testing/build-22
namespace. No client-account installer has been created from Sagar's binding.

Sagar requested complete testing of both roles on his phone before the client
call. The [phone checklist](build-22-phone-tests.md) records every case as Pending
until actual phone and saved-file evidence arrives. Signing is not a phone pass.

## Build 22 implementation candidate 8 December 2026

103 automated tests pass using the bundled Python runtime. `git diff --check`
passes. Tests cover source-gallery copies/history/submission recovery, optional
weights and kg conversion, value retention and Shopify receipt mismatch rejection,
HFR SKU acceptance, root/build/directory guards, stale-row stock safety and oldest
request selection, source identity/hash/review changes, duplicate assignments,
cover durability, private snapshot rendering, migration/refresh, activation rollback
and isolation of Test-shortcut writes. These are generator/fixture results.

Actual migration staging: 1,646 files backed up and copied; original and staged
registers compare equal at 149 products (53 LIVE, 8 IN_PROGRESS, 88 NEW), no
pending stock requests or register-reader problems. The Mac write/read probe
passed. Sagar confirmed the client saw his test folder on her phone. Neither
proves all new shortcut actions/parameters work on both phones.

New account references, signing, Test-copy installation, phone JPEG/HEIC extension
handling, full intake/resume/correction/status/stock checks and final cutover are
pending. No new phone result or actual printer result is claimed. See
[build 22](build-22.md) for fixture/cutover steps. Installed predecessors remain
Client 20 / Operator 21; original activity and identity blocks are preserved.


## Shipping averages and draft image holds — 29 November 2026

Fresh Shopify before/after reads verified SAR-004 and SAR-005 changed to DRAFT
with Online Store publication false. All 25 launch variants with supplied
averages match: SAR 500 g, SKZ 750 g, MIN/DUP 250 g and JEW 100 g. The five
Home Decor weights were preserved. A field comparison verified no changes to
prices, costs, stock, content, media IDs/order or other product/publication states.

Both register rows moved to IN_PROGRESS/manualHold through logged, archived,
recoverable transitions. Original publication times and all other row fields
were preserved. Queue readback excludes both from automatic work, reports them
as heldProducts and has no conflicts or pending transactions. The 77-check suite
passed, including rejected stale/mismatched hold proof, hold retry idempotency,
preservation of publication time after a resumed publication, and recovery at
each write phase. Skill validation passed after the new weight/hold instructions.

## Thirty-product launch catalogue — 26 November 2026

The requested MIN-003–005 batch completed with one source photo and one explicit
final-image approval per SKU. Each has a product hero and notebook lifestyle
view with disclosed illustrative scale, no measured dimensions and no unsupported
material or hidden-mechanism claims. Fresh Online Store publication checks and
logged register transitions verified MIN-003 at ₹1,250/cost ₹850, MIN-004 at
₹1,350/cost ₹850 and MIN-005 at ₹2,200/cost ₹1,200, each with one tracked piece.
Archived legacy matches were preserved.

A final read of all current active/draft standard-SKU products returned exactly
30, all ACTIVE and Online Store published. The register has the same 30 LIVE
rows, five per SAR/SKZ/DUP/JEW/HOM/MIN category. Prices, costs and links match;
single default variants, inventory controls, shipping/tax settings, taxonomy,
READY media and featured heroes passed. No duplicate/blank SKUs, duplicate
titles, reused full descriptions, missing product types, register conflicts or
pending transactions were found. All 30 weights remain zero pending averages.
The unrelated MIN-007 IN_STOCK request remains pending, and MIN-006–018 remain
NEW outside this batch. Readymades remain on hold. Original generated images,
prompts, ordered hashes, actual approvals and audit receipts are retained
privately; temporary source/working images were cleaned. No physical print
check was performed as part of this batch.

## Operator album menu — 26 November 2026

Operator build 21 replaces free-text album entry in photo repair with the seven
existing CATEGORY_ALBUMS choices. A simulated run for each album, using the
same photo name in all seven albums, verified selection from only the chosen
album, preview of that photo and metadata saved to the requested SKU. All 74
generator checks passed with temporary PDF dependencies available.

The signed Operator file was decoded and its operator-account folder binding,
build-21 first menu and all three inlined album-menu entry points were verified.
No manual album-name input remains in the Operator bundle. The private iCloud
folder **Periwinkle Operator Install - Build 21 - 2026-11-26** contains the signed
installer, instructions and SHA-256 manifest; the copied bytes match the signed
source. Client build 20 remains the current client release. No register/photo
metadata was changed. iPhone Replace and actual menu verification remain pending.

## Four-product batch — 24 November 2026

The frozen batch completed all four submissions, one pasted source photo per
SKU, with verified Online Store publication and logged LIVE register entries:

| SKU | Product | Selling price |
|---|---|---|
| PBS-SAR-003 | [Teal Blue Saree with Pink Striped Pallu](https://periwinklebysherry.com/products/teal-blue-saree-with-pink-striped-pallu) | ₹2,999 |
| PBS-SAR-004 | [Yellow Saree with Taupe Geometric Pallu](https://periwinklebysherry.com/products/yellow-saree-with-taupe-geometric-pallu) | ₹12,500 |
| PBS-SAR-005 | [Plum Checked Saree with Teal Patterned Pallu](https://periwinklebysherry.com/products/plum-checked-saree-with-teal-patterned-pallu) | ₹11,500 |
| PBS-SKZ-001 | [Black Unstitched Salwar Suit with Colourful Geometric Motifs](https://periwinklebysherry.com/products/black-unstitched-salwar-suit-with-colourful-geometric-motifs) | ₹7,850 |

Fresh Shopify and register reads verified exact SKUs, matching prices/costs,
unique titles and descriptions, populated product types, one Default Title
variant each, tracked quantity one, DENY overselling, taxable false and shipping
required. All eight images are READY at 1122 × 1402 px, with the intended model
hero first and one supporting textile detail per product. Each listing has its
appropriate category collection and existing plain-colour references; none has
gift tags or gift membership. Historical archived SAR-003 and SKZ-001 listings
were left untouched. Zero shipping weights remain the existing unresolved setup
item. No pending transactions, stock requests or register problems were found.

The first Salwar Kameez submission validated the current taxonomy as
aa-1-23-10, Salwar Kameez & Suit Sets, replacing the stale skill baseline.
Sagar explicitly requested a model wearing a salwar kameez visualization.
The hero preserves the photographed neckline, motifs, checked hem and tasselled
coordinating fabric; the listing identifies the sale as unstitched and the model
as one possible tailored look. The category prompt records this distinction and
retains a fabric-presentation fallback when design evidence is insufficient.

The helper preserved submission identity, prices, stock fields and Shared Album
references while logging processing, canonical URLs and publication. Working
image copies were deleted after verified upload/publication; private prompts,
hashes and receipts remain outside Git. Fourteen later NEW submissions were
visible at the closing audit and were left unclaimed for the next invocation.

## First real two-product batch — 22 November 2026

The add-products skill completed PBS-SAR-001 and PBS-SAR-002 from the shared
register using one pasted source photo per SKU. Both are ACTIVE and published
to the Online Store, with canonical links and LIVE/publishedAt register entries.
Each has one Default Title variant, its exact SKU, register-matching price/cost,
tracked quantity one, DENY overselling, taxable false, requiresShipping true,
Saris taxonomy, existing colour references and Periwinkle Sarees membership.

Merchant review corrected the first product's gift classification and fabric-first
presentation. It now has the Indian-model editorial hero featured and its two
original supporting images retained. The second followed the revised image and
no-gifts rules from the start: model-led teal saree hero plus a supporting detail,
with the unrelated fish-print background/hanger excluded from the product.

All five media are READY and both featured IDs match their intended model heroes.
No gift tags or gift collection membership remain on either new listing. A final
active/draft search returned exactly two products with unique titles/SKUs,
different descriptions and populated product types. The register reader found no
record problems or pending stock requests; the processing helper reported no
remaining products or pending transactions. Zero shipping weights are retained
under the existing convention and remain an unresolved store setup item.

The second SKU reused the current batch context and verified operation shapes,
without additional schema discovery. Its image calls completed in about 21 and
24 seconds; direct upload_image with original generated paths succeeded for both.
Product metadata, variant settings, colour, media references and compare-and-set
inventory were completed in one mutation after readiness checks. Every root's
userErrors was empty. Its persisted idempotency key and inventoryInitialized
checkpoint prevent repeat initialization on resume.

Private receipts, image hashes, prompts and full API verification snapshots remain
under ignored product-ops/local/; job/transaction metadata and activity events are
in the shared operations folder. Temporary working source/generated copies were
removed only after media/publication verification. Source Shared Album references,
submitted records, price/cost, stock fields and previous history were preserved.

## Build 20 — selling-price labels and live intake, 22 November 2026

Sagar confirmed PBS-SAR-001 and PBS-SAR-002 are real final submissions. Both
have NEW rows, valid prices and confirmed Shared Album references. The client's
B1 now physically prints the previous SKU-only label; the earlier blank output
also affected native templates and the printer self-test, so it was independent
of the shortcut. The user has not identified which physical adjustment resolved it.

The operator's iPhone initially showed No matching products and a direct Saree/1
lookup failed. Opening Files → Periwinkle Product Operations → register → NEW
made Register show the products, consistent with iCloud loading/sync rather than
missing data. Source and folder bindings were not changed for that recovery.

Build 20 adds selling price beneath the SKU in all three entry points: New
Product after sharing, Client → Print Product Label, and Operator → Register →
Prepare SKU label. Reprints now read the current register price, not the original
submission. The PDF remains 50 × 30 mm; ASCII Rs. avoids an unsupported rupee
glyph. Cost and status never enter its printed content. Add/Print remain manual.

All **73 tests pass**, including strict PDF parsing, unchanged byte lengths/xref
offsets across variable SKU/price lengths, price validation, line positioning,
read-only reprints and current selling-price sourcing. A generated sample PDF
was rasterized and visually checked: centred SKU above a smaller price line.
These checks alone do not prove NIIMBOT imports or physically prints the new
layout. Sagar subsequently replaced Operator on his phone and confirmed the new
label displays successfully, clarifying that the amount is the selling price.
No exact SKU/amount or physical build-20 print was reported in that confirmation.
Use an existing real product for the client's two-line print check.

All three build-20 files were Apple-signed and decoded. Client has 979 actions;
Operator has 2,132. Each complete action graph matches a fresh generator after
UUID normalization. Operator-account Client/Operator and client-account Client
retain their correct separate folder bindings. The client's single installer,
README and hash manifest are in **shortcuts/client-build-20**. The operator's
two installers, instructions and manifest are in the private **Periwinkle
Operator Install - Build 20 - 2026-11-22** folder. Copied bytes were verified.
The Mac editor confirms both installed role menus now say build 20. Operator's
phone replacement/display was confirmed by Sagar; his operator-account Client
testing copy was imported on the Mac for iCloud sync. The import briefly exposed
the former build-19 Client as Client 2; it disappeared as replacement completed.
The final library contains seven shortcuts: the two roles and five personal
shortcuts, without a duplicate or diagnostic tile. The client's own-account
phone installation and new physical price-label test still require confirmation.
The two preceding build-19 installer folders were ZIP-backed up and
moved to recoverable Mac Trash, leaving only build 20 visible in iCloud. Signed
build-19 rollback files and the verified folder backup remain privately local.

Only the explicitly identified dummy PBS-SAR-003 was removed: its submission,
NEW row, submission event, photo link and pending-photo marker. A five-file ZIP
was read back and verified before moving the files to recoverable Mac Trash.
All ten files for the two real products were hash-checked unchanged. The source
folder structure, settings, real records, CSV snapshots and Shared Album images
were preserved; the user handles the dummy album photo separately. The private
backup/manifest remain under ignored product-ops/local/backups/. Since the
latest dummy's submission is gone, the next suggested saree number is 003.

## Mac Shared Album export — 22 November 2026

Sagar approved enabling Shared Albums on the Mac; iCloud Photos remained off.
The Sarees album synced with five photos. Native Photos → File → Export →
Export Unmodified Original produced a valid 4032 × 3024 JPEG (2,114,628 bytes),
with the filename matching the previously confirmed iPhone reference. It was
decoded and visually checked, then the temporary image/directory were removed.
The source photo, operational data and Shopify were unchanged.

The separate Shortcut CLI prototype did not pass: its runs returned exit zero
without image or text-report output. The missing input-type declaration was
noticed; enabling Files did not produce a successful command-line run. Do not
claim this as a verified unattended Shortcut export. Both temporary diagnostic
installations were removed; the Mac library is back to seven shortcuts. Source
and reproduction notes are in [Mac photo export](mac-photo-export.md).

## Build 19 — original release and rollout history

20 November 2026. The eight operation builders are now inlined into two
self-contained role bundles, each with four first-menu choices and one account
binding. No Run Shortcut dependencies or installed helpers are required.
Client has 911 actions and Operator has 2,104 actions. After Sagar explicitly
approved Apple signing, all three files were signed: operator-account Client
and Operator, plus client-account Client. Each signed payload was decoded and
its complete action graph compared with a fresh builder after UUID normalization.
The folder bindings match their intended private references and differ between
accounts. Apple's signed payload omits WFWorkflowName; the filename determines
the imported name.

The private **Periwinkle Operator Install - Build 19 - 2026-11-20** iCloud folder
contains both operator-account files, README.txt and a SHA-256 manifest. The
shared **shortcuts/client-build-19** folder contains only client-account Client,
README.txt and manifest.json. Staging rechecked the client binding/current menu;
copied file bytes were verified. No account identifiers or installers are committed.

Mac import did not complete: the native Import dialog kept Open disabled for
the signed file, and subsequent UI access timed out. No new installed role tile
was observed. Files-based iPhone installation and runtime checks are pending;
the existing build-18 operation tiles/installers remain available.

The full generator suite passes **54 tests**. New checks compare every inlined
branch with its original operation after UUID/root normalization, verify menu
structure and branch stops, and restrict record-file deletion to Register
exports. Client packaging rejects wrong account bindings, stale build menus and
extra old-operation files before writing.

**21 November readiness review:** All 54 tests were rerun successfully and
GitHub reported a clean, conflict-free merge. The verified pre-reset backup
shows SAR-008 with source shared_album_confirmed, a complete pending marker
and an IN_PROGRESS register row. This establishes successful posted-photo
confirmation and subsequent operator processing for that test record. It does
not identify which installed shortcut version ran or establish a later Register
preview. No blocking source issue was found; the PR is ready for review/merge.

Formal confirmation of both installed build-19 role menus and Register preview,
delayed-sync resume, cross-account matching, removal behaviour and physical B1
printing remain rollout checks. Keep older local signed installers for rollback.
No records or photo metadata are reset by bundling itself; the separate,
explicitly requested dummy-data reset is recorded below.

**Installer-folder cleanup:** At Sagar's request, the private operator build-18
folder and shared client-build-11/client-build-18 folders were moved out of
iCloud to Mac Trash after an 18-file rollback archive was hash-verified under
ignored product-ops/local/backups/. The missing private operator build-19 folder
was restored from the signed local files and its account binding/action graphs
were rechecked. Only private operator build 19 and shared client-build-19 remain
as iCloud installer folders; both current manifests match their file bytes.
Installed operation tiles, personal shortcuts, records and Shared Albums were
unchanged. Older installers remain recoverable locally, without cluttering Files.

## Sequential product-processing skill — 22 November 2026

Sagar chose one manual photo handoff per SKU: invoke the skill in a fresh session,
read the queue, request one photo from the existing preview shortcut, finish its
images/listing/publication/register updates, then ask for the next. The canonical
add-products skill now describes that flow and has a Codex discovery symlink and
UI metadata. Manual Gemini editing, image upload and Shopify-link/status entry
are removed from the normal agent route; tool-enforced approvals still apply.

The logged helper is covered by **16 filesystem tests**, including CLI read-only
queue/claim execution, full state transitions, row/event preservation, retries,
interruption after five write phases, publication recovery with a fresh receipt,
client corrections, link changes, pending out-of-stock requests, conflicts and
fresh-session ownership. The full suite passes **70 tests**. The skill's official
frontmatter validator passes; setup recreation/rerun checks now include agent
jobs, transaction intents and temporary metadata staging.

These were isolated fixtures, not live iCloud/Shopify writes. No production
records, images, prices, inventory or products were changed while updating the
skill. A full real product batch and fresh-session host UI discovery remain to
be observed in actual use; tests do not establish image fidelity or API success.

## Test register reset for real intake

21 November 2026. Sagar explicitly requested clearing the dummy register to begin
real products. The reset removed nine test submissions and their current/history
rows, stock requests, event logs, CSV rows and photo-link/pending metadata.
All 77 data files plus settings.json and sku-start.json were backed up in a
hash-verified private ZIP under ignored product-ops/local/backups/; originals were
also moved to recoverable Mac Trash. Reproducible folder markers were excluded
from the ZIP. An earlier incomplete backup was not used for the reset.

Post-reset checks found zero products, stock requests, events, photo links or
pending links; Product Register, Stock Requests and Activity Log CSVs contain
headers only. Configuration and existing folder identities stayed unchanged,
preserving account references. All seven SKU starts were already zero and were
left unchanged, so each category's next suggestion is 001. Signed installers,
unrelated root documents and Shared Album photos were preserved. No Shopify
products were changed. Old test album posts/physical labels require separate
review; an already open Numbers document can still show an old snapshot.

## Prior verified phone state — build 18

20 November 2026. Sagar confirmed that Register now successfully previews the
existing PBS-SAR-006 Shared Album photo. Read-only inspection confirms its
reference is now shared_album_confirmed, with the actual uploaded UUID name
and album date. The original selection's name and date both changed on upload.
The explicit Text conversion fixed the invalid Dictionary Value If seen on iPhone.

The full generator suite now passes **46 tests**, including complete folder
creation and rerun preservation of settings, SKU high-water marks, records and
photo metadata. The new intake/post/client-confirm/resume flow, cross-account
delivery, deletion behaviour and physical B1 printing remain rollout checks;
the successful Register test is not proof of those separate paths.

Cleanup removed Photo Lookup Check from the synced library (14 → 13 shortcuts,
with the eight operational and five personal shortcuts retained). The Mac UI
confirmed removal; phone propagation was not separately observed. Twenty
explicit temporary/superseded directories were moved to Trash after verifying
a private 125-file rollback archive. Current build-18 installers, account
references, the prior stable client-build-11 package and all live operations
records/Shared Albums were preserved. Diagnostic source builders and automated
tests remain reproducible; disposable signed exports and test images were cleaned.
The private development archive is not a backup of the live operations register.

The setup script now creates photo-links, photo-pending and shortcuts alongside
all record/archive folders. [Recovery](recovery.md) covers restoring data versus
recreating structure and rebinding both accounts after a new folder is created.


Tested on 3–5 November 2026 with shortcuts signed on a Mac on macOS 27.0.1 and synced through
iCloud. Records were checked by reading the files.

## Passed on iPhone

| Test | Result |
|---|---|
| New Product: submit with photos | Records and log saved correctly |
| Duplicate SKU in a different case | Rejected |
| Update Stock: unknown SKU | Rejected with the agreed message |
| Update Stock: new request, and the same status as on record | Request saved; the second asks first |
| Fix Product: correct prices while NEW | Row, submission and log updated |
| Fix Product: after work started | Refused, asks to message the operator |
| Fix Product: cancel, then resubmit the same SKU | Worked, with history kept |
| Work on Product: start, bad link, good link to READY_TO_PUBLISH | Worked |
| Work on Product: move back from READY_TO_PUBLISH | Worked, with old versions kept |
| Publish Products: one product | Published 1, Skipped 0, Need URLs 0 |
| Process Stock Requests: complete | LIVE and OUT_OF_STOCK together, as intended |
| Register: all three views, twice each | Opened in Numbers with the right data, no errors |
| Shopify link in Numbers | Opens when tapped |
| Leading zeros in Numbers | `="0012"` keeps them; plain and quoted don't |
| Share to the real Shared Album | Posted, with the caption shown as a comment |
| 500 dummy records | Listing about 5 s, reading about 1 min 50 s |

## Passed on iPhone: category menu and numbering

Tested on 4 November 2026.

| Test | Result |
|---|---|
| New Product suggests the next number | `002` after `001`, with `PBS-DUP-002` on the price screens |
| Each category counts separately | Saree suggested `001` while Dupatta was at `002` |
| Starting numbers | A fake file with `SAR: 408` suggested `409` |
| Changing the number to an existing one | `1` was read as `PBS-DUP-001` and rejected as a duplicate |
| Entering `0` | Rejected |
| Update Stock and Fix Product by category and number | Found `PBS-DUP-001` from `1`; `99` wasn't found |
| Cancelling the latest submission | Its number was suggested again |

## Passed on the client's iPhone

Tested on 5 November 2026 with the client's own Apple Account. Records were read on the Mac.

| Test | Result |
|---|---|
| Client's account reaching the shared folder | The client's `folderref` file reached the operator's folder |
| Folder reference | Different account IDs from the operator's, so the client does need a separate build |
| Installing from the shared folder, not AirDrop | All three shortcuts installed |
| New Product, Update Stock and Fix Product | Records and log entries reached the operator's folder, with the source shown as `client` |
| Operator picks up the client's product | Work on Product listed it on the operator's phone and moved it to `IN_PROGRESS` |

## Not tested yet

| Test | Why it matters |
|---|---|
| Process Stock Requests: Reject and Skip | Built, not run |
| Work on Product: mark LIVE directly, and Correct a product's prices | Built, not run |
| Publish Products: products with bad links, or a deselected product | Built, not run |
| Several stock requests or products in one batch | Only one at a time has run |
| Searching and filtering in Numbers | Expected to work, not checked |
| Tapping EDIT in Numbers | May create a copy. Worth checking before sharing. |
| Deleting an old Numbers copy | No copy has been created in testing, so that step hasn't had to act |

## Photo search

Tested on iPhone, by searching Photos for an exact SKU posted in the caption of a Shared
Album photo.

- **Result:** not found. The caption is stored as a comment on the photo.
- **Not tried:** partial SKUs, or searching again after a long wait.
- **Suitable for daily use:** no. The register is the dependable lookup, using the
  submitted date to find the photos.

Also tested on 5 November 2026 with an iCloud Shared Photo Library between the client's and the
operator's accounts: searching for the caption didn't work, so it was ruled out.

## Home Screen

Tested on 5 November 2026.

- **Operator's iPhone:** a Home Screen icon opens New Product's first menu straight away.
- **Client's iPhone:** New Product didn't open from the Shortcuts widget or a Home Screen icon, and its
  first menu was waiting when the Shortcuts app was opened separately. It works from inside the app.

The two builds differ only in their folder reference, so the difference is probably in the phone: its
iOS version, model or settings. That isn't confirmed. A one-action shortcut made on the client's
phone would show whether all shortcuts behave this way there.

## Numbers

Shortcuts offers actions for adding rows to Numbers, but third-party guides report none for
reading or updating them. That wasn't tested directly, because this design doesn't use them.
So Numbers is a view of the records, not where they live. No `.numbers` workbook ships with
this system; Numbers opens the CSV files that Register creates.

## NIIMBOT printing experiment

18 November 2026. A separate **New Product – Print Test** was generated, signed
with Apple's tool, imported into Shortcuts on the Mac, and verified in All
Shortcuts. It contains four app/share handoff routes using `PBS-TEST-PRINT` only.
The PNG preview was checked for readable, centred text. The 9 production builder
checks and 3 experiment checks passed (12 total); these are structural checks,
not printing tests.

**iPhone result:** v1 synced, option 4 opened Preview with the label image
instead of NIIMBOT, and option 1 also failed to open NIIMBOT. Inspection of the
Mac editor showed an empty app selection.
The builder used legacy identifiers plus `WFApp`. A v2 probe using static
`WFSelectedApp` descriptors was rebound on Mac import to `com.apple.MRT`;
inspection of an exported shortcut confirmed this. V3 now uses a Text action
with NIIMBOT's bundle ID as a runtime variable for both Open App and Open In,
plus a fifth route with Apple's native Ask Each Time picker. The signed v3 was
imported and its runtime target verified in the Mac editor. All 12 structural
checks pass. Do not run v1 or v2 for further tests. These results do not yet
demonstrate whether NIIMBOT can import an image.

**V3 iPhone result:** the operator confirmed that option 1 opens NIIMBOT. This
confirms iPhone sync and runtime app lookup; clipboard paste is not yet checked.
Option 4 also opened NIIMBOT, but the label image did not appear. This is a
successful app launch, not a successful image import or print.
Option 3 showed NIIMBOT under More in the Share sheet; selecting it opened
NIIMBOT but did not display/import the label image either.

The B1 is with the client in Bangalore; the operator has no printer. These tests
are on the operator's phone. Actual printing needs the client's phone and B1,
and cannot be confirmed from the operator's app launch tests.

**PDF experiment:** NIIMBOT's official B1 page advertises PDF import, so a
separate **New Product – PDF Print Test** was built, signed, imported and verified
in the Mac library. It offers direct Open In and Share sheet routes. A single
50 × 30 mm vector PDF with `PBS-TEST-PRINT` was rendered and visually checked;
page dimensions, text, wiring and record-free action scope are checked by tests.
The operator confirmed PDF option 1 opens NIIMBOT's Crop and split screen with
`PBS-TEST-PRINT` visible and can add the label. The screenshot confirms that
import stage; no printer was present. Share PDF and physical printing remain
untested.

**Build 10 integration:** New Product now offers Prepare SKU label after album
sharing. Print Product Label checks the existing submission before a reprint,
without any record writes. Both use native iPhone actions to generate the
actual SKU's PDF, rather than the static test payload. All 18 checks pass;
strict PDF parsing, stream lengths, xref offsets, page dimensions, exact SKU
text, growing numbers and invalid inputs are covered. Two rendered sample
labels were visually checked. The operator's original shortcut was exported
to `product-ops/local/printing-test/New Product.before-labels.shortcut` before
replacement, and the rebuilt folder reference matches the original. Updated
New Product and Periwinkle – Print Product Label were installed on the Mac.
Shortcuts retained the old editor as New Product 2; it was renamed
**New Product – Previous Version** to distinguish it from the updated intake.
The client build 11 package was later staged in shared iCloud Drive (see below);
installation on her phone is not yet confirmed.

**Experiment cleanup:** at the operator's request, the four installed test
shortcuts (New Product – Print Test, v2, v3, and New Product – PDF Print Test)
were deleted from the Mac's iCloud Shortcuts library. The deletion dialog
specified all iCloud devices; the Mac library was checked and none remain.
Phone propagation was not directly observed. Updated New Product, Print
Product Label and the named previous-version backup were retained. Source
builders and automated tests remain in the repo for reproducibility.

**Pending:** dynamic SKU PDF generation on iPhone, full intake/label flow,
client installation, native app picker, clipboard paste, text sharing, Share PDF,
NIIMBOT-provided iPhone actions, and actual B1 printing. PNG import has failed
to produce visible content through both tested handoffs on the operator's phone. No product
records were created or reset by the agent. See
[the experiment](new-product.md#niimbot-printing-experiment--18-november-2026).

## Build 11 — category selection and client release

18 November 2026. Work on Product → Move a product back and Correct a product's
prices now use category plus number. The obsolete full-SKU helper was removed.
All other manual product selectors already used category/number; list-based
selectors remain lists. Regression checks verify both changed branches and
the absence of the old full-SKU prompt. All 20 automated checks passed.

Eight operator-account workflows and four client-account workflows were built
and signed with Apple's tool. Every signed file was decoded to verify its
folder reference, the references differ between accounts, and no signed
workflow contains the old full-SKU prompt. Work on Product's signed menu says
build 11. The installed operator version was backed up as
`product-ops/local/printing-test/Work on Product.before-build-11.shortcut`,
replaced on the Mac, and inspected in the editor to confirm build 11. The old
410-action duplicate was removed after identifying the new version; one current
Work on Product remains in the library.

The four signed client files, README.txt and manifest.json were staged in
**Periwinkle Product Operations/shortcuts/client-build-11/**. All four copied
files were read back and their SHA-256 hashes matched. No operator copies or
folder-reference exports were placed in that package. Source and exact rebuild
commands are in [Building and signing](building-and-signing.md#build-all-workflows-from-scratch).

**Not yet confirmed:** iPhone sync for the operator update, build 11 category
selection on iPhone, installation of the client package, dynamic SKU PDF
generation on the client phone, and physical B1 printing/roll size. No register
records were created, reset or changed while preparing this release.

## Build 12 — Register browser

20 November 2026. Register adds Browse products (status/category filters), Find
a product (category/number), a detail screen, Copy SKU, Copy Shopify link and
Prepare SKU label. The original three tables remain under Export to Numbers.
The browser ignores non-SKU/conflict filenames and gives the furthest status
precedence when old copies remain. It never repairs records.

All 23 automated checks passed, including plist serialization, no record writes
or sharing from inspection, and no JSON loading while building the product
list. Only previously iPhone-tested action types are used. These checks do not
establish the new combined flow's behaviour on an iPhone.

**Pending phone checks:** first menu says build 12; All statuses/All categories;
each specific filter; empty matches; category/number lookup; product details;
SKU/link copying including a missing link; label handoff; all three CSV exports;
and stale-copy precedence. No product records were created, reset or changed.

The signed build 12 Register file was decoded to verify the operator's folder
binding and first menu. Its 188-action build 11 signed predecessor is preserved
at `product-ops/local/printing-test/Register.before-build-12.shortcut`. The
native export/import panels had disabled confirmation buttons and later Mac
computer-use connections timed out repeatedly. **Register build 12 is prepared
but not installed**; the existing synced Register remains unchanged. The local
installation file is `product-ops/local/releases/build-12/install/Register.shortcut`.

### Shared Album check

Following Sagar's request, a separate read-only **Periwinkle – Photo Lookup
Check** was generated, signed and decoded. An identical copy plus README.txt
was staged in **Periwinkle Product Operations/shortcuts/photo-lookup-check/**;
source/copy SHA-256 hashes matched. This check contains no account folder
reference, file writes, image export, clipboard or Share action. It is not one
of the client's operational shortcuts and is not installed in the Mac library.

All 25 checks now pass, including two checks restricting the photo investigation
to read/display actions and requiring an Album filter in both search modes.
Find Photos, image metadata and Quick Look in this combination still require
phone testing. Automatic SKU-to-photo linking and previews in Register/Work on
Product are **not implemented** pending that result, cross-account matching and
removal behaviour. No persistent preview cache or duplicate image store was
created. The Shared Album remains the intended photo source of truth.

**Operator iPhone result, 20 November 2026:** Sagar ran Browse Shared Album
against **Miniatures Available**. The screenshot reports 413 photos, matching
the album's actual item count confirmed by Sagar. Album retrieval passed this
check. The accompanying Photos info screen shows `IMG_0338` and JPEG format;
that does not establish whether Shortcuts' Name property includes an extension.
Use the exact Name value in the diagnostic's Photo metadata alert for the next
lookup, without inventing or appending an extension. The original installed
diagnostic prompt's “including extension” wording was too restrictive; source
instructions now say “exactly as shown.” Filename retrieval, cross-account
matching, album-removal behaviour and production integration remain pending.

### Shared Album name lookup and corrected preview passed

20 November 2026. Sagar confirmed that entering the exact photo name **without
an extension** returned one result inside Miniatures Available. The first
preview attempt failed with “an action could not be found”: the generator used
`is.workflow.actions.quicklook`, which is invalid. Version 2 replaces it with
`is.workflow.actions.previewdocument`; its signed actions were decoded and the
correct final identifier verified. An identical signed file and README were
staged in `shortcuts/photo-lookup-check-v2/` in shared Drive. Sagar then confirmed
that the correct image opened. Album lookup, exact-name lookup, image metadata
and the corrected preview action are now in the phone-tested action set.

## Build 13 — metadata-only product photo links

Register and Work on Product now use `photo_links.py`. A confirmed link saves
only album name, exact Photos Name and Date Taken, in a separate
`photo-links/<sku>.json` file. Viewing rechecks Album AND Name, then compares the
saved photo date; missing matches show unavailable and multiple matches offer
a chooser. No image copy or persistent preview collection is saved. Register
previews linked photos before product details, and Work on Product does so
before Start changes status. Its View or link product photo branch only views
or changes the separate photo metadata.

All 29 automated checks passed. Checks cover serializable workflows, block/
output ordering, only phone-tested action types, no product/stock/activity
writes from Register inspection, metadata-only link saving, and required Album
membership in every photo query. Signed build 13 Register (785 actions) and
Work on Product (662 actions) were decoded: their normalized action graphs
match current source and both retain the correct operator folder binding.
The signed build 11 predecessors are backed up in
`product-ops/local/releases/build-13/backups/`.

Mac installation again timed out. An attempt to stage account-bound operator
files in the client-shared folder was rejected by automatic approval review
because of the embedded operator folder reference; that command did not run.
A safe alternative succeeded: a **new private folder at the operator's iCloud
Drive root**, named **Periwinkle Operator Install - Build 13 - 2026-11-20**,
holds Register.shortcut, Work on Product.shortcut, README.txt and manifest.json.
Both copied files' SHA-256 hashes matched. No operator files were added to the
client-shared folder, and no product, stock or image records were changed.

**Still pending:** operator installation and the complete link/save/view flow
on iPhone, first-use handling when photo-links does not exist, ambiguous/missing
matches, photo removal using only an explicitly disposable image, Register
filters/exports, and automatic preview before Start. Cross-account auto-linking
in New Product is not implemented; the four client shortcuts remain unchanged.

## Build 14 — first-use photo linking

20 November 2026. On the operator's iPhone, Register build 13 stopped with
**Photo Album Not Found**, displaying an empty album name before offering Link
or change photo. Read-only inspection confirmed that photo-links did not yet
exist in the shared folder. The previous missing-path/blank placeholder check
was insufficient; this is a first-use failure, not an incorrectly typed album.

Build 14 enumerates the actual root folder and actual link files. Only an exact
SKU filename match sets photoLinkFound to yes. No matching file means no JSON
parse and no Photos call. Incomplete album/name/date metadata also skips Photos
and allows the user to replace the link from the product actions.

All 33 checks passed. A control-flow harness executes the generated preview
against fake folders and deliberately treats blank Text as an item/value.
Regression cases cover no metadata folder, a missing link with stale variable
contents, each missing metadata field, and a valid exact SKU filename with or
without .json. The cases verify that missing/incomplete links never call Photos.
Existing safety, serialization, PDF and action/block checks also pass.

**Pending phone check:** replace both operator shortcuts with build 14; Register
→ Find a product → category/number → details → Link or change photo should now
be reachable on first use. Confirm one link, rerun that SKU and check its photo.
The previously confirmed album/name/preview primitives still pass, but the
complete corrected link/save/view flow and removal behaviour need confirmation.
No shared product, stock, activity or image records were changed by this fix.

The build 14 signed Register (819 actions) and Work on Product (696 actions)
were decoded and normalized against current generator output; both action
graphs and operator folder bindings matched. Filename aliases, README.txt and
manifest.json were prepared locally, then copied to the newly created private
operator iCloud folder **Periwinkle Operator Install - Build 14 - 2026-11-20**.
Both copied shortcut hashes matched the manifest. Operator files remain outside
the client-shared folder. Installation and the corrected full flow still need
the operator's phone confirmation.

## Build 15 — saved-link discovery and automatic intake references

20 November 2026. The operator confirmed linking PBS-SAR-001, but Register
showed no preview. Read-only inspection found a valid photo-links/pbs-sar-001.json
pointing to Miniatures Available / IMG_0340 with a photo date. The metadata was
saved correctly; no relinking was required.

The lookup used nested loops with a plain Repeat Item reference. Apple's
Shortcuts guide documents distinct names for nested repeat items. After the
regression harness was corrected to model those names, the existing valid-link
case failed with zero photo queries. Separating folder discovery and file
enumeration reproduced a red-to-green fix. The source still uses a positive
found flag and complete-field checks, preserving build 14's first-use fix.

Sagar then required linking during client intake rather than operator searching.
New Product now captures the first selected photo's exact Name/Date Taken and
the category's configured Shared Album, and saves metadata before the Share
sheet. It performs no second photo chooser. The seven new proposed album names
use Periwinkle - followed by the category name, documented in New Product and
both package READMEs. The client must create/join the Shared Albums and invite
the operator. Existing links retain their original album names.

All 35 checks passed. Intake tests execute capture/save for all seven categories,
verify the first selected photo is used, parse the saved JSON metadata, and
verify that New Product saves the reference before Share without asking for a
second photo selection. The saved-link regression and all previous generator,
PDF, serialization and record-safety checks also pass.

Three operator-account signed files were decoded and matched current source:
Register (833 actions), Work on Product (710) and New Product (190). All four
client-account files were likewise decoded and verified, including New Product
(190). The operator/client folder bindings differ and match the corresponding
saved references. Both copied packages' file hashes were verified.

**Delivered:** private iCloud root folder **Periwinkle Operator Install - Build
15 - 2026-11-20**, containing three filename aliases for the operator's phone,
README.txt and manifest.json; existing shared operations folder at
**shortcuts/client-build-15/**, containing only the four client-account files,
README.txt and manifest.json. Client New Product changes; the other client files
are included for recovery. No operator files went into the shared package.
Signed predecessors remain locally backed up under build-15/backups.

**Pending phone checks:** the existing PBS-SAR-001 link previews without relinking;
one own-account dummy intake posts to the assigned Shared Album and previews in
Register without manual linking; and one client-to-operator dummy intake verifies
name/date preservation across Shared Album upload and separate Apple Accounts.
Sagar can run the own-account test with the operator New Product file; he must
not install the client's account-bound file on his phone. Removal behaviour
also remains unverified. No product, stock, image or photo-link data was created,
reset or edited by the agent while preparing the release.

## Build 16 — fractional-second tolerance and mismatch diagnostics

20 November 2026. Sagar created PBS-SAR-006 and posted its photo to Periwinkle -
Sarees; Register reported Photo unavailable. Read-only inspection confirmed an
automatic client_intake reference to IMG_0499 with original Date Taken ending
in 21:32:28.548+05:30. The product/submission and photo-link record exist. The
exact date/filename metadata of its album copy has not yet been confirmed.

A regression fixture with that original timestamp and an album copy reporting
21:32:28.000+05:30 reproduced the exclusion: zero previews. Build 16 strips only
fractional seconds from both comparison keys, leaving the original saved
metadata untouched. Exact whole-second, filename and album matching remain.
The same fixture now previews. A different second or different album remains
excluded. This establishes a code defect and its correction, not proof that
fraction loss is the cause on the user's device.

The control-flow harness now returns nonempty mock photo query results and
executes candidate-date filtering and preview actions. All 37 checks pass.
No filename matches yields Photo unavailable with the searched name; filename
matches with a different date yields Photo date differs and shows recorded and
candidate dates. This avoids attributing every rejection to removal or sync.

**Pending:** lookup/preview of IMG_0499 using the existing phone diagnostic,
then full Register preview of the existing PBS-SAR-006 with build 16. No new
product, manual relink, image copy or metadata edit is needed for this test.
Cross-account intake and deletion behaviour remain pending. New Product and
client build-15 actions are unchanged; only two operator files need updating.

## Build 17 — capture the posted asset after upload renaming

20 November 2026. The operator's diagnostic found one photo in Periwinkle -
Sarees. The album Name was 7C8E0E8D-1633-49BF-8BC5-AC26EB68C6EB rather than
intake's IMG_0499. Exact-name lookup initially failed with a pasted line break,
then found and previewed the correct image when entered on one line. This
confirms a changed upload name, independently of any fractional-date issue.
Build 16 was superseded without phone delivery.

New Product build 17 snapshots existing album names before Share and persists
only a pending metadata record. After posting, it finds newly added album names
and shows the image for client confirmation (a chooser when several are new).
Only then does it save the actual album asset name/date as shared_album_confirmed.
Fix Product can resume this confirmation after sync, including when work has
started; that branch changes photo metadata only. Operator preview does not
confirm unreviewed album additions. Pending snapshots are replaced with small
completion markers, without deleting files or storing any image copies.

All 43 tests pass. The harness executes a complete upload-renaming case with
both name and date changed, confirms the album asset, saves canonical metadata,
then views that newly saved reference. Other cases cover empty-before albums,
pending sync, multiple new additions, missing/invalid/completed snapshots,
verified-name recovery, date precision, and album/date mismatch exclusion.
Existing PDF, native action allowlist, serialization and record-safety checks
also pass. The generator uses previously phone-tested action identifiers.
The complete new phone interaction remains unverified.

All eight signed workflows were decoded and normalized against current source:
operator Register 991 actions, Work on Product 868, New Product 390 and Fix
Product 340; client New Product 390, Update Stock 108, Fix Product 340 and Print
Product Label 54. Both account bindings match their own saved references and
are distinct. Copied file hashes were verified. Four operator filename aliases
are in the new private iCloud root folder **Periwinkle Operator Install - Build
17 - 2026-11-20**; four client-account files are in the existing shared folder
**shortcuts/client-build-17/**. No operator artifacts were put in the shared
client package.

The agent backed up only PBS-SAR-006's photo-link JSON locally under ignored
build-17/metadata-backups, then changed its photoName to the exact user-verified
album name and marked source verified_shared_name. Build 17 will retrieve that
unique album asset's actual date and convert it to shared_album_confirmed on
view. No product row, price, stock, activity record or image file was changed;
no product was resubmitted. Other photo references were left untouched.

**Pending:** view existing PBS-SAR-006 with build 17 without relinking; create
one new dummy product, post and confirm its actual album photo, then view it in
Register; finish a delayed post through Fix Product; client-to-operator
confirmation and deletion behaviour. Clients should finish photo confirmation
before creating another product in the same album.

## Build 18 — explicit text typing for dictionary-based If actions

20 November 2026. The operator supplied an editor screenshot showing
photoLinkFound is yes, dictionary reads for source/sku/albumName, then an If on
Dictionary Value with an empty comparison and the error “Please choose a value
for each parameter in this action.” This identifies an imported condition/type
problem before actual photo lookup, independently of album membership or sync.

Build 18 materializes string dictionary fields through Text actions before
comparisons and predicates. source, state and beforeNames are now explicitly
text, as are photo identity fields. All 44 automated checks pass, including a
new regression check prohibiting a text comparison directly on an untyped
Get Dictionary Value output. Prior simulations treated dictionary values as
Python strings and did not model iOS import/type inference; their passing
results did not validate this device behaviour.

**Pending:** replace Register only from the private build-18 package, verify the
first menu says build 18, and view the existing Saree 6 reference. The other
changed workflows use the same fix. No product or photo metadata was changed
for this rebuild; the existing user-verified shared name remains available for
one-time date capture. Full intake/post/confirm/preview and cross-account tests
remain pending.

All eight build-18 signed workflows were decoded, their normalized actions
matched current source, and account bindings matched the respective saved
references (which differ between roles). Operator action counts: Register
1007, Work on Product 884, New Product 396 and Fix Product 346. Client counts:
New Product 396, Update Stock 108, Fix Product 346 and Print Product Label 54.
The private iCloud root package **Periwinkle Operator Install - Build 18 -
2026-11-20** contains four install aliases, README and manifest. Client-only
files are staged at shared **shortcuts/client-build-18/**. All copied hashes
matched. No product or photo metadata was changed for this delivery. The
operator is asked to replace Register alone first and test existing Saree 6,
before updating the other installed workflows.
