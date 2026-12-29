# Product operations

**In testing:** [Accessories and colours](accessory-colours.md), Client build 34 and Operator
build 35: a new Accessory category with one SKU per colour. Not released.

**Current release:** **[Client build 33](client-build-33.md)** (faster lookups; phone-tested,
not installed for the client yet) and **[Operator build 32](operator-three-actions.md)**, which has
three actions (find, browse, photos) and faster lookups. An agent does the rest of the
operator's work from a SKU and the change. Find was timed on the phone with build 31.

[Miniature size-image tracker](miniature-size-images.md): source-backed dimension
images, exact-image approval and verified upload status; first entry PBS-MIN-023.
Also records the installed Shopify Admin material-entry field for existing products.

[Legacy catalogue cleanup](legacy-catalogue-cleanup.md) records the completed
archived-product removal and verification; it is not a new deletion request.

**Current replacement — build 27:** [Client material corrections](build-27.md)
now work for started/LIVE products. Client build 26 installation is confirmed;
its NEW-only restriction caused the reported exit. Build 27 retains cover
preservation/category controls. Native build-27 acceptance remains pending.
The release entries below describe earlier rollout stages.

**Previous release — build 26:** [Adding photos keeps the cover](build-26.md),
including build 25's material-condition fix and build 24's category controls.
New source references need review without removing the recognition cover.

[Deferred scalability work](improvements.md#scalability--deferred-not-implemented):
C14 is not needed for the Operator after build 32, which uses a small part of C13; C15 is still deferred.

**Earlier correction — build 25:** [Typed string conditions](build-25.md) fix the
client's blank `rowStatus` comparison when correcting material. It includes
build-24 category controls. Replacement installers use the same account folders;
native phone retest is required.

**Earlier release — build 24:** [Shared category controls](build-24.md) pause new
SAR/MIN/RED submissions while SKZ/DUP/HOM/HFR/JEW remain enabled. One shortcut
replacement is required; later toggles use shared settings. It includes and
supersedes the prepared build-23 material update. Current phones do not enforce
the policy until updated.

[Client correction checklist](client-fixes.md) covers blocked miniatures, the
three saree holds and the completed archive and numbering reset for sarees.

**Earlier release — build 23:** [Optional fabric / material](build-23.md) is implemented and signed for both roles. Device installation remains pending; replace all writers before recording material. Build 22 remains the installed predecessor.

[Shared folder handoff and existing-product photo preparation](shared-handoff.md)
explains where the client can save her folder-reference shortcut, where her
installer is kept and how to collect real per-SKU photos in the active folder.

**Build 22 active — 8 December 2026:** [Periwinkle Operations](build-22.md) is the authoritative shared folder. Both installed roles use separate account references and support their full menus without reinstalling. Client 20 / Operator 21 and their old-folder instructions are historical; keep those writers retired. See [current handoff](shared-handoff.md) for installation and photo migration.

How a new piece gets from the client to a live Shopify product, and how stock
changes reach Shopify, using Apple Shortcuts, a shared iCloud folder, optional
Numbers exports and the operator's agent-assisted listing workflow.

These shortcuts keep the record of what's been submitted, what's being worked on,
and what's live or out of stock. They never change Shopify. Shopify is updated by the
operator, by hand or with the **add-products** skill. The skill uses each complete verified Drive gallery, with
pasted legacy sources as a fallback, and completes images, listing, publication and logged
register updates through a controlled helper. This supersedes decision 24's
read-only/manual-handoff boundary; see [agent processing](agent-processing.md)
and [decision 37](../decisions.md#37-process-products-one-by-one-with-a-photo-handoff-and-logged-agent-updates).

## The shortcuts

The installed releases are **Periwinkle - Client build 22** and
**Periwinkle - Operator build 22**, using the active client-owned folder.
Client starts with five choices (Register first); Operator had four choices until build 32. Only Client is shared with the
client; the operator can install both for testing. One operation runs per launch.
The generator keeps operations modular and inlines them into the two files,
so neither file depends on other installed shortcuts.
All three label entry points now print the selling price below the SKU. Reprints
use the current register price; costs never appear on the label. The client has
confirmed physical SKU-only printing on the B1; the new price layout needs a
print check with the current installed build.
[Role shortcuts](role-shortcuts.md) covers installation, updates and migration.
Each operation still has its own page and diagram.

| First-menu operation | Role | What it's for |
|---|---|---|
| [New Product](new-product.md) | Client | Submit a new piece with its photos |
| [Print Product Label](new-product.md#print-again-without-resubmitting) | Client | Prepare or reprint a submitted piece's SKU label in NIIMBOT |
| [Update Stock](update-stock.md) | Client | Report that a piece is out of stock or back in stock |
| [Fix Product](fix-product.md) | Client | Correct a price or cancel a wrong SKU, until work starts |
| [Register](register.md) | Client | Find or browse products |
| [Find a product, Browse products](operator-three-actions.md) | Operator | Look up a product's details |
| [View or manage product photos](operator-three-actions.md) | Operator | See, add, replace or remove originals |

Removed from the Operator in build 32, now done by an agent: [Work on Product](work-on-product.md),
[Publish Products](publish-products.md) and [Process Stock Requests](process-stock-requests.md).

Also here:
- [Agent processing](agent-processing.md): invoke the skill, inspect one SKU's
  complete source gallery, approve generated images and review the live listing.
- [Rebuild and share a release](building-and-signing.md#build-all-workflows-from-scratch):
  reproduce both role bundles and stage the client's single account-bound file in iCloud.
- [Installation](installation.md): setting up a phone, and sharing with the client.
- [Recovery / setup from scratch](recovery.md): client ownership/sharing, complete
  folder scaffolding, source-image restoration, SKU numbering and account references.
- [Backup plan](backup.md): versioned copies outside the shared folder, independent
  encrypted storage, hydration checks and a tested restore. Deployment is pending.
- [Mac photo export](mac-photo-export.md): verified Photos UI export, temporary
  working copies and the still-experimental command-line shortcut route.
- [Building and signing](building-and-signing.md): recreating or changing the
  shortcuts, and the iPhone behaviours they're written around.
- [Listing checklist](listing-checklist.md): what a Shopify listing needs.
- [Test report](test-report.md): what has been tested, and what hasn't.
- [Improvements](improvements.md): fixes and ideas to pick up later, on hold until the
  client's phone has been tested.

## How a product moves

```mermaid
flowchart LR
    C["Client:<br/>New Product"] --> NEW
    NEW -->|"Agent starts it"| IP[IN_PROGRESS]
    IP -->|"Lists it in Shopify,<br/>then adds the link"| RTP[READY_TO_PUBLISH]
    RTP -->|"Agent publishes<br/>and checks it"| LIVE
    NEW -->|"Fix Product:<br/>wrong SKU"| X[Cancelled]
    LIVE -.->|"Agent holds it<br/>as a draft"| IP
    RTP -.->|"Agent moves it back"| IP
```

Publication status and stock status are separate. A product can be `LIVE` and
`OUT_OF_STOCK` at once, and changing one never changes the other. A link alone
never makes a product `LIVE`: Shopify has to be checked first.

## How a stock change moves

```mermaid
flowchart LR
    C["Client:<br/>Update Stock"] --> P[PENDING]
    P -->|"Agent updates Shopify,<br/>then completes it"| D[COMPLETED]
    P -->|"Agent rejects it"| R[REJECTED]
    D --> S["Product's stock status<br/>and update time change"]
```

The client reports a status, or how many pieces to add. Every variant tracks its
quantity and stops selling at zero
([decision 16](../decisions.md#16-every-variant-tracks-stock-and-stops-selling-at-zero)),
so bringing a piece back in stock means entering a number in Shopify. Most
pieces are one of a kind, so that's usually 1.

## Daily routine

**Client** — open Periwinkle - Client, then choose the operation.
1. New piece: run New Product, pick the category, and tap through the suggested number.
   Review its optional weight, prices and all originals; Drive saves the full
   gallery automatically. Shared Album posting is optional. Choose **Prepare SKU label** to
   open its PDF in NIIMBOT, tap **Add**, and print the label for the piece straight
   away ([decision 25](../decisions.md#25-the-client-prints-the-sku-label-right-after-submitting)).
   For a retry, use **Print Product Label**, without submitting the product again.
2. Sold or back: run Update Stock.
3. Typed something wrong: run Fix Product straight away. If work has started,
   message the operator.

**Operator** — use [agent processing](agent-processing.md) for the usual listing route.
1. Invoke **$add-products** in a fresh Codex session in this repo, or **/add-products**
   in Claude Code. The agent reads the queue and claims only the current SKU.
2. The agent fetches that SKU's complete verified Drive gallery, prepares its
   images and draft, then shows the final image set for your approval. After
   approval it publishes, saves the link and records LIVE, then fetches the next
   eligible gallery. Manual photo transfer is only needed for missing/unusable
   sources; existing identity holds remain in place.
3. Review the final product links and any blocked items. Printing/attaching labels
   remains manual for the client. Ask the agent for `stock` to handle stock requests.

To change one product, give the agent the SKU and the change. Status-only agent
requests are read-only.

## Where the data lives

Everything is in the client-owned shared **Periwinkle Operations** folder at
the top level of her iCloud Drive. It stays outside the app-owned `Shortcuts`
folder. The operator is invited with change access. See [setup from scratch](recovery.md)
for the explicit scaffold, separate account references and activation boundaries.

```text
Periwinkle Operations/
  settings.json                     Root ID, schema, mode, minimum build and defaults
  sku-start.json                    Each category's starting number
  products/<sku>.json               What was submitted. Used to spot duplicates
  products/_cancelled/<time>/       Cancelled submissions
  register/<STATUS>/<sku>.json      A product's current row, in one status folder
  register/_replaced/<time>/        Every earlier version of a row
  register/_cancelled/<time>/       Rows of cancelled submissions
  stock-requests/PENDING/<id>.json  Waiting for the operator
  stock-requests/COMPLETED/<id>.json
  stock-requests/REJECTED/<id>.json
  stock-requests/_handled/<time>/   The original of each processed request
  log/<time>-<sku>-<event>.json     One file per event, never changed
  views/*.csv                       Tables for Numbers, rebuilt on demand
  galleries/<sku>.json              Complete source manifest and approved cover metadata
  gallery-assets/<sku>/             Source originals and generated image bytes
  gallery-history/<sku>/            Retained revisions and cover evidence
  migration/                       Root activation/reconciliation receipts
  Product Photo Inbox/             Optional manual photo collection, UNCONFIRMED area
  Shortcut Exchange/               Client reference handoff and client-only installers
  shortcuts/                       Versioned client packages
  photo-links/<sku>.json            Legacy album/name/date reference only, no image bytes
  photo-pending/<sku>.json          Pending album-name snapshot, then completion marker
  agent/jobs/<sku>.json              Agent submission identity, stage and Shopify/media IDs
  agent/transactions/<uuid>.json     Recoverable before/after row and event intents
  agent/tmp/                        Mac-only scratch, not required on phones
```

File names use the SKU in lowercase, which makes duplicate checks
case-insensitive and exact. The SKU as typed is kept inside the file, so
hyphens and leading zeros survive. Every folder holds a `_keep.txt`: please
leave those in place. [Installation](installation.md#initial-files) lists what the
folder needs before first use.

**Why one small file per event:** two phones editing one file can produce sync
conflicts and lost records. New files can't overwrite each other. The product records
that get overwritten are a product's row and, when the client corrects prices, its
submission. Photo links and pending snapshots are also updated during client
confirmation or recovery. Only one person edits those at a time: the client while it's `NEW`, the
operator after that.

**Storage:** JSON records are small, but original photos and generated images
now live in this folder and consume the client owner's iCloud storage. Shared
Albums are optional. Gallery metadata and image bytes must be backed up together;
row/version history inside the same shared folder does not survive its deletion.

### Record fields

| Table | Fields |
|---|---|
| Product row | `sku`, `costPrice`, `sellingPrice`, `productStatus`, `stockStatus`, `shopifyUrl`, `submittedAt`, `publishedAt`, `lastStockUpdateAt`, `operatorNotes`, optional `weightGrams`/`weightBasis`/`weightSource`, optional `material` |
| Stock request | `requestId`, `sku`, `requestedStockStatus`, `requestStatus`, `requestedAt`, `processedAt`, `operatorNotes` |
| Activity log | `timestamp`, `sku`, `eventType`, `previousValue`, `newValue`, `source`, `notes` |
| Photo link | `version`, `sku`, `albumName`, `photoName`, `photoTakenAt`; intake also sets `source` |

Log event types: `PRODUCT_SUBMITTED`, `PRICE_CORRECTED`,
`SUBMISSION_CANCELLED`, `PROCESSING_STARTED`, `SHOPIFY_URL_RECORDED`,
`PRODUCT_PUBLISHED`, `STATUS_MOVED_BACK`, `STOCK_REQUESTED`,
`STOCK_REQUEST_COMPLETED`, `STOCK_REQUEST_REJECTED`.

## SKUs

- The format and codes are in [sku-codes.md](../sku-codes.md): `PBS-<CODE>-<NNN>`.
- The client picks a category and a number, and the shortcut builds the SKU. New
  Product [suggests the next number](new-product.md#how-the-number-is-chosen). This
  replaces the client's notebook.
- **Before using a category that has older products,** set its starting number. See
  [Installation](installation.md#initial-files). Otherwise the register starts at `001`,
  which may match an SKU already in Shopify.
- Operator manual lookup also uses category plus number. Retired SKU formats
  are not offered during this catalogue rebuild.
- Duplicates are only checked against this register, not against SKUs already
  in Shopify. If an old product is still active with the same SKU, Shopify
  won't warn you here.

## Known limits

- **Numbers is a snapshot.** Each table is rebuilt when Register runs. Typing
  into it changes nothing and is lost on the next refresh. Shortcuts can only
  add rows to Numbers, not read or update them, so a live workbook can't do
  duplicate checks or status changes.
- **Gallery identity still needs human care.** Register shows the cover followed by
  all current originals. Photos of different physical pieces must not share one
  SKU; an album caption is not proof. Blocked identities stay blocked until resolved.
- **Shared Albums are optional.** New intake saves Drive originals before its
  final submission marker. Interrupted copies need Manage product photos on the
  same SKU. Legacy album references still require the original asset to exist.
- **Captions don't update.** The register remains authoritative for prices,
  weights/material and publication; an old shared caption is not current data.
- **Sync isn't instant.** A record reaches the other phone once iCloud syncs,
  usually in seconds. Offline, a duplicate check only sees what's on that phone.
- **Time zone.** Times use the phone's own zone. They're right for Asia/Kolkata
  while both phones are set to India, and the offset is stored with each time.
- **Speed.** Reading records takes about 0.2 seconds each, so Register took
  about 2 minutes for 500. Lookups also list each folder they check, about 5
  seconds per 500 files, so Update Stock will slow down as the catalogue grows.
- **No automatic rollback.** Shortcuts can't catch errors, so a stopped run can't
  undo itself. Flows save the new record and log first, and move the old file
  last, so a failure leaves at worst a spare copy. Fix a wrong status with
  [Move a product back](work-on-product.md).

## Current follow-up

Build 23 installation/material acceptance remains pending on both phones; keep
minimum build 22 until confirmed. Remaining device checks are recorded in the
[phone matrix](build-22-phone-tests.md). Prior identity blocks remain separate
from successful gallery migration. The next resilience task is the
[backup plan](backup.md); no recurring backup runner has been deployed.
