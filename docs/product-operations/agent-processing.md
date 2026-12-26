# Processing products from Drive galleries

**Build 22 active — 8 December 2026:** [Periwinkle Operations](build-22.md) is the authoritative shared folder. Both installed roles use separate account references and support their full menus without reinstalling. Client 20 / Operator 21 and their old-folder instructions are historical; keep those writers retired. See [current handoff](shared-handoff.md) for installation and photo migration.

Sagar invokes **add-products** in a fresh agent session with the Periwinkle repo,
the iCloud operations folder, Shopify connector and image-editing tool available.
The skill reads the actual queue and fetches each SKU's complete verified source
gallery directly from Periwinkle Operations. It prepares that product's draft
and final generated images, then Sagar approves the image set once. After
publication and verification, it fetches the next eligible gallery automatically.
Manual image transfer is only a fallback for missing/unusable legacy sources.

```text
Client submits → NEW
Agent claims current SKU → IN_PROGRESS
Agent fetches all Drive originals → checks/generates/uploads and completes draft
Agent records verified store URL → READY_TO_PUBLISH
Agent shows the final images; Sagar confirms once → image approval recorded
Agent publishes and verifies Online Store availability → LIVE
Agent fetches the next eligible SKU's Drive gallery
```

After invoking the skill, final generated-image approval is the normal manual
listing step. Source transfer, Shopify upload, URL recording and status updates
are handled by the agent. Physical label printing remains with the client.
This skill change needs no shortcut rebuild; the separately prepared build-23
material update still requires its own installation on both phones.

## Starting a new session

Use **$add-products** in Codex, **/add-products** in Claude Code, or explicitly
ask the agent to process the new register products. The canonical skill lives
in .claude/skills/add-products; .agents/skills/add-products links to it for Codex
repository discovery. See the official [Codex skill-discovery guide](https://learn.chatgpt.com/docs/build-skills).

The normal invocation requests processing through publication. `status` is
read-only; `list SKU` stops at a prepared draft; `live SKU` validates and publishes
an agent-owned prepared listing. Updating the skill does not itself run a batch.
The skill does not watch the register in the background.

## Efficient processing and resume

The 10 December skill revision uses a shorter entrypoint and conditional references:
listing rules/API shapes once per fresh processing session, only the current
category's imagery prompt, and recovery/setup/history documents only when needed.
Approval replies resume the current SKU's saved review/IDs rather than restarting
setup. The canonical skill and .agents symlink are the same file.

Use the read-only compact helpers instead of dumping the entire queue/history:

```bash
python3 .claude/skills/add-products/product_context.py queue
python3 .claude/skills/add-products/product_context.py current --sku PBS-MIN-065
```

The first prints eligible products and blocked/held counts; add `--details` when
the user requests reasons. The second validates the current submission/source
bindings and hashes, shows saved review/IDs and stops early for existing blocks.
It does not decide visual correctness, infer user approval or verify Shopify.
The helper's `record` action saves complete actual connector evidence privately
and emits only its path and all errors, including partial-success mutation errors.
Shared writes still use Register/Gallery helpers and immediate ID checkpoints.

Keep a dedicated product-processing chat. At a completed-product boundary,
a fresh chat can resume from the frozen batch path and shared jobs without the
shortcut-development conversation. Preserve actual approval evidence across any
handoff; a READY row alone is not approval. Reuse valid generations, operation
shapes and batch mappings. Refresh the visual Register once per handoff/end,
after all that handoff's LIVE/READY/block changes, while verifying each durable
cover individually. The full execution notes are in the skill's
[low-usage reference](../../.claude/skills/add-products/references/low-usage.md).

The entrypoint went from 3,049 to 1,443 whitespace-delimited words (53% shorter).
That measures instruction size, not Codex quota savings. Image generation still
uses included usage; compare actual Usage readings for similar products and image
counts before promising a throughput improvement. Standard speed and a lower-cost
model/ordinary reasoning are options for routine runs; model/speed changes remain
the user's choice. Separate API billing or an external image provider has not
been configured. This revision changes no shortcuts or live product data.

Products explicitly held as Shopify drafts for image refinement are excluded
from default batches and reported separately. The register uses IN_PROGRESS
with manualHold metadata because its status folders have no DRAFT value. Original
publication time, link, stock and prices are preserved. Resume only on an explicit
request for that SKU, with approval of any refined gallery before republication.

The session needs filesystem access to the shared iCloud folder and the relevant
Shopify/image tools. A mobile chat or Shopify connector alone does not supply
that file access. Mac Photos and Shared Album link fetching are unnecessary.
If originals are cloud-only, request download before declaring them missing.
An incomplete gallery, unreadable image or mixed identity needs repair for that
SKU only. The client can finish Manage product photos in its existing record;
do not create a duplicate submission or clear an existing identity hold.

`gallery_ops.py inspect --sku SKU` returns ordered absolute `sourceFiles` plus
their hashes and current revision. Inspect every original, use those files as
generation references, and bind approval to the source revision/hashes. Generated
covers are not source originals. On resume, refetch from Drive if temporary
working files were cleaned up; avoid asking for already stored images again.

Only the current SKU is claimed. Other NEW submissions stay editable until their
turn. The agent freezes a candidate list per invocation, refreshes each row and
uses the corrected register prices. Blocked/ambiguous items are reported while
independent items can continue. Pending stock requests are reported separately;
a listing batch does not process them or publish through an unresolved out-of-stock
request. Ask for `stock` or `correct` to handle requests or fix a product; see
[build 32](operator-three-actions.md#who-does-the-removed-work).

## What the agent completes

The skill checks SKU collisions, observes product facts from every Drive original,
prepares a premium 4:5 editorial hero and genuine supporting image/detail, inspects
the files, fills the listing checklist, creates/reuses a draft, configures its
default variant, price/cost, inventory, category/metafields, tags and collections,
uploads and attaches finished media, publishes to the Online Store and verifies
the result. It then records the product URL, LIVE status and publishedAt with
the same activity-event schema used by the operator shortcuts.

The hero uses an Indian model for apparel and a close-up of an Indian model's
face wearing the actual jewellery. Jewellery's second image is product-only on
a restrained aesthetic table. Miniatures use a styled hero followed by a wider
tabletop lifestyle image with notebook scale context, as in PBS-MIN-005. Disclose
illustrative scale when dimensions are unmeasured; a close-up does not replace
this second image. Other objects use a styled product scene. All apparel gallery images show a model wearing the finished
product, with a complementary second pose or drape rather than a zoomed hero; never use fabric presentations or flat lays. The
approved saree workflow adds full-length side and back worn views, ordered hero,
side, back, complementary worn view. Keep model and styling consistent and do
not invent unseen pallu or reverse-face details. The
skill includes [category prompts](../../.claude/skills/add-products/references/product-imagery.md)
and a [verified API fast path](../../.claude/skills/add-products/references/shopify-fast-path.md)
so each fresh session can reuse the successful operation shapes and resolve
store settings once per batch. The example Banarasi art direction does not
authorize Banarasi/silk/zari claims for unrelated products.

No product is marked as a gift, at any price or in any category. A separate
gifting automation is [deferred](improvements.md#deferred-gifting-automation).

Unknown optional fabric/dimension/origin details are omitted, not invented.
Missing required information or a misleading image blocks the affected SKU.
After generation and draft preparation, the skill shows the complete final image
set and asks for one explicit image confirmation before publication. It records
the decision against the exact ordered image hashes in the SKU working folder.
The listing stays DRAFT/READY_TO_PUBLISH while waiting; unchanged approved images
do not require a second confirmation. Connector-enforced approvals may still
require a click and remain separate from this merchant image review.

## Register writes and recovery

read_register.py remains read-only. register_ops.py is the authorised operator
writer for this workflow. It supports only start, ready/link, publish, metadata
checkpoint and transaction recovery. It does not change submission records,
cost/selling prices, stock fields, settings or photo mappings.

Before every mutation it checks the current row fingerprint. Earlier rows go
to register/_replaced/agent-UUID/, with PROCESSING_STARTED,
SHOPIFY_URL_RECORDED and PRODUCT_PUBLISHED logs attributed to operator. A
publication receipt derived from a fresh Shopify verification is required for
LIVE; the helper itself is not a Shopify API client.

agent/jobs/<sku>.json stores submission-bound checkpoints and Shopify/media IDs.
agent/transactions/<uuid>.json stores the intended before/after row and event.
agent/tmp/ is only for atomic metadata staging, not image caching. Restore the
entire agent directory with the other operational data after accidental deletion.

The helper uses atomic local file replacement and a local advisory lock. iCloud
is not a distributed database: another phone's simultaneous edit can still
arrive later. Maintain one editor per SKU. Unexplained changes/conflict copies
are preserved and reported rather than overwritten.

On interruption, inspect pending transaction intents and use the skill's
documented recover command. Publication recovery requires a fresh Shopify
receipt. Completed operations are no-ops on retry. A new session resumes
agent-owned unfinished rows, reuses verified draft/media IDs and never restocks
a product that may already have sold. It does not automatically adopt unrelated
manual IN_PROGRESS work. Temporary image files stay outside shared metadata and
are removed once final Shopify media is verified.

## Validation boundary

The helper is tested against isolated filesystem fixtures, including interruption
after each write phase, stale rows, publication receipts, link corrections,
conflict copies and retry behaviour. Those tests do not establish actual Shopify
creation or image quality on their own. The first live run on 22 November
published PBS-SAR-001 and logged its register transitions successfully. Merchant
review then replaced its fabric-first presentation with an Indian-model hero,
retained both detail images, and removed gift classification. Shopify verified
the hero first, all three media READY and only Sarees collection membership.
The second product, PBS-SAR-002, subsequently completed the full route with a
model-led hero and one supporting detail. Final Shopify/register reads verified
both products live, unique SKUs/titles/descriptions, correct prices and one-piece
tracked inventory, no gift membership and an empty processing queue. Zero shipping
weights remain the known store setup limitation. See [the batch audit](test-report.md#first-real-two-product-batch--22-november-2026).

The 24 November batch subsequently published SAR-003, SAR-004, SAR-005 and
SKZ-001 with model heroes, supporting details and verified LIVE register entries.
It also verified the current Salwar Kameez taxonomy and the merchant-requested
tailored visualization for unstitched sets. Later submissions remain queued for
the next invocation; see [the four-product audit](test-report.md#four-product-batch--24-november-2026).
