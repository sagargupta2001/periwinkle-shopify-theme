# Building and signing

**In testing, Client build 34 and Operator build 35:** [accessories and colours](accessory-colours.md). The
source now builds these; the entries below describe what is installed.

**Operator build 32:** [three actions and faster lookups](operator-three-actions.md). Operator
only.

**Client build 33 passed its phone test:** [faster lookups](client-build-33.md). The client still has to install it.

**Client build 28 is staged for installation:** [initial quantities and restock requests](build-28.md).

**Build 27:** [material corrections](build-27.md)
work for started/LIVE products, with a current-row reread before saving. Client
build 26 installation is confirmed; build-27 native acceptance remains pending.
It includes typed conditions, cover preservation and category controls.
Earlier release notes below describe historical rollout stages.

**Earlier build 25:** [typed string guards](build-25.md) fix
the client material-correction import error and retain build-24 category control.
Signed/staged copies are verified; native phone retest is pending.

**Earlier build 24:** [shared category controls](build-24.md) plus
the optional material field. Signed predecessors are backed up privately; phone
installation remains pending. Existing build-22 account references remain valid.

**Earlier build 23 material update:** [Fabric / material](build-23.md) changes both role bundles. Replace every writer before using it; build 22 remains the installed predecessor until phone confirmation. Existing account folder references are reused.

**Build 22 active — 8 December 2026:** [Periwinkle Operations](build-22.md) is the authoritative shared folder. Both installed roles use separate account references and support their full menus without reinstalling. Client 20 / Operator 21 and their old-folder instructions are historical; keep those writers retired. See [current handoff](shared-handoff.md) for installation and photo migration.

The installed build-22 baseline used distinct client and operator account
references to the active Periwinkle Operations root. Those references remain
valid for build 28. The client confirms build 26 installed; record each role’s
actual version after replacement.
Sagar's package is private **Periwinkle Install - Sagar**; the client's package
is shared **Shortcut Exchange → Ready to Install**. Activation preserved the
signed files at that activation; this does not remove the need to replace
roles for build 28. Build-22 installation notes are historical; use the current
rebuild commands below.
Change the generators, not the installed shortcut: app-only edits disappear on
rebuild. Every operational workflow can
be recreated from source plus the two private account-specific folder references.
See [Recovery](recovery.md) before recreating a deleted operations folder.

## Sources

| File | Purpose |
|---|---|
| `build.py` | Modular operation builders, two role bundles, account binding and Apple signing |
| `shortcutlib.py` | Plist actions, variables, menus and control flow |
| `photo_links.py` | Legacy category albums, confirmation and pending snapshots |
| `drive_galleries.py`, `gallery_ops.py` | Complete Drive originals, manifests, revision edits and durable generated covers |
| `quick_lookup.py` | Find, browse and record lookups for both roles, without a loop over every file |
| `operations_config.py`, `weights.py` | Shared root/build/category constants and per-item/default weights |
| `migrate_operations.py`, `prepare_fixture.py` | Verified staged migration/activation and isolated phone fixtures |
| `visual_register.py` | Derived offline cover index and Problems snapshot. Pass `--sku SKU` for each changed product to refresh its card without reading unrelated galleries. Omit `--sku` for a full export. |
| `label_printing.py` | SKU + selling-price PDF generation and NIIMBOT handoff |
| `setup_folder.py` | Complete folder structure and non-overwriting initial settings/SKU starts |
| `stage_client_release.py` | Client-only installer package, README and verified hash manifest |
| `.claude/skills/add-products/register_ops.py` | Logged agent start/link/publication updates; independent of installed shortcut builds |
| `test_*.py` | Generator, PDF, photo-flow, folder recovery and data-safety checks |
| `photo_lookup_experiment.py`, `printing_experiment.py` | Reproducible diagnostics; not operational releases |

Signed files, folder references, backups and generated previews stay under
ignored `product-ops/local/`: they can contain account-specific iCloud IDs.
Never commit them to this public repository. Temporary diagnostic exports and
superseded development installers have been cleaned up; their source remains.

## Build all workflows from scratch

Current source is **Client build 34 and Operator build 35**; Client 33 and Operator 32 are the latest releases. The client reports build 26 installed; the shared
minimum remains 22 until every installed writer is confirmed updated. Use a Mac with Shortcuts, Python 3 and internet
for Apple's signing service. For a new system, create/share/scaffold the actual
client-owned root using [Recovery / setup](recovery.md) first; rerunning setup
is not a data restore or an activation.

On each account's own iPhone, export a one-action Get Contents of Folder shortcut
selecting the actual Periwinkle Operations root. Retain the two distinct exports
privately as shown below. Source code alone cannot reconstruct these bindings.
From the repository root, choose fresh output directories:

```bash
python3 product-ops/build/build.py product-ops/local/operator-folderref-build-22.shortcut product-ops/local/releases/build-33/operator-new --role all
python3 product-ops/build/build.py product-ops/local/client-folderref-build-22.shortcut product-ops/local/releases/build-33/client-new --role client
```

The build-22-named references remain valid for build 28 while that root/account
is unchanged; recreated roots require fresh exports. `--role all` creates the
operator account's Client testing bundle and Operator bundle. `--role client`
creates only the client's own Client bundle. `--role operator` produces only
Operator, which is all build 32 needs. `--only` filters bundle names, not operation names. There are no
separately installed helper dependencies; operations are inlined into each role.
The builder signs outputs using Apple's signing service; verify decoded action
graphs, account binding and output hashes before installation.

Keep operator files in private **Periwinkle Install - Sagar**, outside the shared
root. Retain signed predecessors privately. Current installed tiles keep their
canonical names; choose Replace rather than creating numbered duplicates.

## Package the client's file

```bash
python3 product-ops/build/stage_client_release.py product-ops/local/releases/build-33/client-new "/actual/shared/path/Periwinkle Operations/shortcuts/client-build-33-new" --folderref product-ops/local/client-folderref-build-22.shortcut
```

Use the actual root path. Only the single signed Client file is accepted. The
packager checks the supplied client binding, current build/menu, missing/extra
files and signed bytes; a different existing package is never overwritten.
It writes README.txt and a verified hash manifest. This versioned package can
be handed off through **Shortcut Exchange → Ready to Install** as described in
[the handoff](shared-handoff.md). Do not copy raw account references or Operator
installers into that client package. An active root gives active-use instructions;
a staged root's README describes the limited pre-activation phase accurately.

The client opens the client-bound file from Files and chooses Replace. Sagar
replaces both his Client and Operator copies. Complete the [build-28 acceptance](build-28.md)
before raising shared minimumShortcutBuild to 28; source generation/signing is
not proof of phone installation. These commands rebuild installers, not records,
photo galleries or a backup. They do not activate a staged folder.

## Test and install a change

1. Fetch the current main branch and edit the generators. Raise `BUILD` for a Client
   release and `OPERATOR_BUILD` for an Operator release; each first menu shows its own.
   `test_role_bundles.py` fails if the Client changes without a deliberate update.
2. Run all checks from the repo root:

```bash
python3 -m unittest discover -s product-ops/build
```

PDF/printing checks need pypdf, ReportLab and Pillow. The bundled Codex Python
runtime includes them; use it when the system Python lacks them.

3. Build and sign. Decode each signed file with read_workflow() to verify the
   account binding and action graph. Verify copies against SHA-256 hashes.
4. Preserve a signed predecessor as a private file. Close old editors, import
   using the existing name and choose Replace. Verify the build and one current
   tile. Do not create Previous Version tiles in the synced library.
5. Test on an iPhone. The Mac CLI cannot validate interactive prompts or iOS
   import/type inference. A new action identifier must pass phone testing before
   entering TESTED_ACTIONS. Record results in [Test report](test-report.md).
6. Update the workflow page, decisions and recovery instructions as needed in
   the same PR.

**Prior build 18 phone result:** Register successfully previewed the existing
PBS-SAR-006 photo after explicit Text conversion for dictionary comparisons.
The client has since confirmed physical SKU-only B1 printing and two real
submissions. Build 20 adds prices; verify its new layout by reprinting an existing
product. Delayed-sync resume and photo-removal behaviour remain separate rollout
checks; generator tests do not establish those results.

## For a new Apple Account or recreated folder

A folder reference holds account-specific identifiers and cannot be written by
hand. Recreating a folder with the same name does not recreate those IDs.

1. On the intended person's iPhone, create a temporary shortcut with one
   **Get Contents of Folder** action. Pick the actual shared operations folder.
2. Share that shortcut as a file (Anyone/File option), then transfer it to the Mac.
3. Save it privately as operator-folderref.shortcut or client-folderref.shortcut
   under product-ops/local/. Never leave the raw export in the shared folder.
4. Rebuild for that account, replace its installed workflows, then delete the
   temporary reference shortcut. Verify the other account independently.

`read_folder_reference()` extracts the reference; `read_workflow()` decodes raw
or Apple-signed files using openssl, aea and aa. The saved references can be
reused only while they still point to the intended folder.

## Adding an SKU category

Add the code to operations_config.CATEGORIES and, if a legacy album route is
needed, its exact Shared Album name to CATEGORY_ALBUMS. Drive galleries do not
require a Shared Album. Create/share an album only for an optional legacy route,
then rebuild. An unmapped legacy route can prompt for an album name. Set sku-start.json to the highest previously used number when
numbers already exist outside the register; do not reset it during recovery.

## Signing

**Run one build at a time.** Two builds signing at once produced damaged files without an
error. `build.py` now reads each signed file back and removes a damaged one.

`build.py` uses Apple's own `shortcuts sign --mode anyone`. It needs internet,
sends the workflow to Apple for validation, retries transient failures, and
waits between files. Anyone mode allows installation without requiring the
recipient to know the sender; the folder reference remains account-specific.

## iPhone behaviours these shortcuts rely on

These were all found by testing on iOS, and they aren't obvious. `test_build.py` enforces
the ones it can.

| Behaviour | What the scripts do |
|---|---|
| Using any value read from a file after that file moved or was deleted stops the run with a "ToolDialogHandler" error. Copying it to a Text action first doesn't help. | Moving the old file is the last step in each flow, and messages come before it. |
| Getting a missing file fails if the phone hasn't loaded that folder, even with "error if not found" off. | Files are opened only after their folder, or the agent helper's list, names them. |
| Move File can't replace a file of the same name. | `archive()` moves each file into its own timestamped folder. |
| The extension in the item's name sets the saved type, whatever the path says. | Register passes its own `name`. |
| `is.workflow.actions.folder` shows as "Unknown Action", although macOS lists it. | The folder comes from a File action. |
| Asking for a folder during import loops on the Mac. | The reference is built into the file. |
| Unbound parameters can silently pick up odd values. Text fields such as Trim and Match need a text token, not a plain variable. | `text()` is used for these. |
| Opening a sheet: Mail opened when the file was saved as `.json` with no `WFApp` setting. A real `.csv` with `WFApp` set opens Numbers. Which of the two mattered wasn't isolated. | Register does both. |
| Numbers changes `0012` to `12`, even in quotes, but keeps `="0012"`. | Register writes SKUs that way. |
| The number keypad in Ask for Input shows no default answer, and drops leading zeros as you type. The text keyboard does neither. | New Product uses the text keyboard for its suggested number. Update Stock and Fix Product use the keypad and pad the number. |
| The Mac can rebind a static descriptor for an iPhone-only app to another Mac app. Legacy app-selection fields may also be ignored. | The NIIMBOT handoff uses `WFSelectedApp` with a Text action containing its bundle ID, resolved at runtime on iPhone. |
| PNG handoffs opened NIIMBOT without importing anything; PDF Open In reached Crop and split with the label. | Use a `.pdf` label. Add and actual printing remain manual in NIIMBOT. |

Two earlier explanations turned out to be wrong, in case they come up again: the delete
action, and running from a menu, weren't the causes of the ToolDialogHandler error. Delete
and move both work; only values used afterwards fail.


## Additional phone findings from builds 13–18

- Shared Album upload can replace an IMG filename with a UUID and change its
  date. Capture the confirmed posted asset, not the original selection's identity.
- Nested Repeat Item variables have distinct names. Photo folder discovery and
  file enumeration use sequential loops to avoid referring to the outer item.
- A missing-file/blank placeholder was not a safe Has Value gate. Enumerate real
  files and use explicit found flags before parsing or querying Photos.
- An If directly on untyped Dictionary Value imported with an empty comparison.
  Photo fields are materialized through Text before string predicates.
- The Quick Look identifier is `is.workflow.actions.previewdocument`.
  `is.workflow.actions.quicklook` is invalid.
- Metadata snapshots/confirmed references contain no image bytes. Views always
  check current Shared Album membership; no personal-library fallback is used.
