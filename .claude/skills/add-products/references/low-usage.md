# Low-usage product execution

Keep visual judgment and authorization with the agent/user. Use deterministic
helpers for routine context and evidence; they do not publish, approve or write
shared rows. Do not lower image fidelity, skip originals, drop source/stock
checks or invent receipt flags to save tokens.

## Start and resume

```bash
python3 .claude/skills/add-products/product_context.py queue
python3 .claude/skills/add-products/product_context.py current --sku PBS-MIN-065
```

`queue` prints eligible rows and block/hold counts without replaying every blocked
job's history. Add `--details` for a client-fixes/status request. `current` returns
only this submission's fresh row/weight, hashes, sources, job and saved review.
For a known block/hold it stops before hydrating originals. It computes the same
ignored working directory used by the workflow. Neither command writes anything.

The review's `sourceBindingsCurrent` and `generatedBytesMatch` are mechanical
checks, **not** visual QA, actual Shopify verification or user approval. Only
reuse earlier QA when those checks pass and the same exact gallery is evidenced
in conversation. Missing local working copies can be restored from durable Drive
assets; do not regenerate an unchanged approved set by default.

Read shared listing/API instructions once per fresh session, then only changed
or missing sections on resume. Read the current imagery category, not all
categories. Setup/rollout/history references are conditional. Do not reread the
skill when its full contents have just been supplied. `.agents/skills/add-products`
is the `.claude` skill, not a second manual.

## Keep full evidence off the model transcript

Inside the orchestration runtime, retain actual tool results in variables/store,
inspect required fields and **every** `userErrors`/`mediaUserErrors` array, and
save the response without printing the entire object. The `record` command
stores JSON in this SKU's ignored working directory and prints only success,
the evidence path and all errors. It returns nonzero on GraphQL/user/tool errors,
including partial-success mutations, and retains previous versions on retries.
It does not claim the business audit passed or replace immediate shared job
checkpoints of newly created IDs.

For example, after an actual connector response in `result`:

```javascript
function sh(value) { return "'" + value.replace(/'/g, "'\\''") + "'"; }
const evidence = result.structuredContent
  ? { ...result.structuredContent, isError: result.isError === true }
  : result;
const saved = await tools.exec_command({
  cmd: "python3 .claude/skills/add-products/product_context.py record"
    + " --sku PBS-MIN-065 --name draft-query.json --json "
    + sh(JSON.stringify(evidence)),
  max_output_tokens: 500
});
text(saved.output);
if (saved.exit_code !== 0) throw new Error("Inspect recorded Shopify errors");
// Inspect the complete result programmatically; print only relevant IDs,
// actual audited values and failed checks. Do not fabricate an audit summary.
```

Pass a whole response, not hand-selected success booleans. `--json` is optional
when piping actual JSON on stdin. Never print staged upload parameters, image
base64, full schema trees or repeated full snapshots. Use existing checkpoint/
gallery commands with fresh hashes; do not repeatedly rewrite Python orchestration
or GraphQL already available in the batch's saved scripts/operation files.

## Avoid repeated work

- Cache verified store mappings and validated operation shapes for the batch.
  Refresh only after an API/store change, rejected field or missing context.
- Run one complete draft audit and one complete post-publication verification.
  Before activation, recheck current Register facts, stock requests, source and
  approval bindings, and read the Shopify draft's current status, publication,
  featured and ordered media IDs, price and available quantity. If any field
  changed after the audit, investigate and re-audit the affected data first.
- If a media attachment response is slow or missing, check actual ordered
  media, statuses and featured ID as part of the draft audit before retrying.
  Reuse that audit if it passes in full.
- Source inspection, image QA, exact-image approval and final LIVE verification
  remain mandatory. Inspect generated images once; do not reopen unchanged images
  on every approval. Two final images for MIN, four for SAR; no extra variants.
  Save original-size outputs for upload and evidence. When separate approval is
  disabled, keep generation and QA previews compact, with full-resolution checks
  wherever fine details are needed. Show the ordered gallery if the user asks.
- Combine compatible mutation roots and independent reads, preserving dependency
  order, individual errors, fresh fingerprints and inventory idempotency.
- Refresh the changed Visual Register cards at the READY/block handoff or
  batch end. Use the existing export and pass each changed SKU once. The
  command reads gallery bytes only for those SKUs and verifies its saved view.
  Check its returned problems before reporting the requested cards as refreshed.
  Run a full export for initial setup or a requested catalogue-wide refresh.
  Catalogue-wide gallery problems are carried forward until a full export.

  ```bash
  python3 product-ops/build/visual_register.py --sku PBS-SAR-011
  ```

  Use a Python runtime with Pillow. Keep per-product durable cover verification.
- Write concise current-product evidence at handoff. Keep the frozen batch file
  current; update the relevant status paragraph rather than reading/rebuilding
  the entire historical store log. Broader catalogue audits belong at batch end.

## Session and model choices

A dedicated product-processing chat can resume from shared jobs and the frozen
batch, without unrelated shortcut-development history. Start a fresh chat at a
completed-product boundary, with no pending approval, for example:

> Use $add-products in the Periwinkle repo. Resume the saved batch at PATH;
> inspect compact queue/current context and preserve all recorded blocks.

Do not restart setup after every product; that would discard useful batch context.
If handing off while approval is pending, retain the exact review and original
conversation evidence; READY alone must never be interpreted as approval.

Use a lower-cost general model at ordinary reasoning for routine execution when
it meets the image-fidelity bar; use a stronger setting for ambiguous visual
identity or recovery. Let the user select model/speed; do not silently change
them. Standard speed is the economical default recommendation, not a forced
setting. No subagent fan-out for routine per-product work.

Image generation itself consumes included usage. Shorter text/context cannot
eliminate that cost or guarantee a product count per window. Measure before/
after on comparable categories and image counts using the actual Usage screen.
Do not claim measured savings from file word counts. A separately billed image
API or external image workflow is an optional future change requiring explicit
choice/configuration; never switch credentials/billing or generation providers
as part of this optimization.
