# Operations backup and restore plan

9 December 2026. **Proposed; no recurring backup job or new remote destination
has been deployed.** Private migration/development snapshots exist, but are not
an ongoing backup of the current live dataset. Client-owned Periwinkle Operations
contains the register, history, source photos, approved generated images and
automation checkpoints. The public Git repository backs up source code only.

## Recommended layers

| Layer | Role | Limits / implementation status |
|---|---|---|
| iCloud Recently Deleted | First recovery attempt after an accidental deletion | Eligible files: up to 30 days; permanent deletion cannot be undone. Not a retained snapshot of earlier file contents. Available now, not restore-tested here. |
| Versioned private Mac snapshots | Fast restore of one file, one SKU or the full root | Recommended first implementation: capture every hour while Mac is awake and reachable, and before migrations/releases/batches. Store outside all iCloud-synced/shared directories. Not deployed. |
| Independent encrypted backup repository | Recovery after Mac loss, account access loss or widespread deletion | Recommended second destination: external disk with versioned backups, plus an independent cloud repository for offsite recovery. Destination/credentials and rollout remain to be selected. |
| Client-private iCloud snapshot archives | Optional extra copy using the client's storage | Must be outside the shared operations folder; use dated archives, never a deletion-propagating mirror. Same Apple Account remains a shared failure domain. Supplemental, not the sole backup. |

Recommended starting point: a read-only backup runner on the operator's Mac,
versioned snapshots locally plus a separately controlled encrypted restic
repository off-device. Restic supports local and remote repositories, configurable
snapshot retention and selective restoration. A Time Machine disk is a useful
additional Mac-wide layer; explicitly verify that the downloaded shared-folder
bytes appear in a recoverable backup. The client keeps using the same shortcuts.
Sources: [restic repositories](https://restic.readthedocs.io/en/stable/030_preparing_a_new_repo.html),
[retention](https://restic.readthedocs.io/en/stable/060_forget.html),
[selective restore](https://restic.readthedocs.io/en/stable/050_restore.html).

A Mac backup job only runs while the Mac is available; “hourly” is not a guarantee
of protecting changes still on a phone or not yet synced/downloaded. If continuous
coverage is needed, use an always-on Mac signed into the invited operator account.
Do not add an expensive full-image copy to every phone product submission.

## What each complete snapshot contains

Capture the **entire active root**, including unknown future files, not just JSON
or the current register: settings/SKU starts; submissions and cancellations;
register/current rows and replaced/cancelled versions; stock requests and handled
originals; activity log; gallery manifests, originals, generated covers and history;
agent jobs and transaction intents; migration receipts; optional inbox photos and
client installer packages. Include legacy photo-link/pending metadata. Derived
views may be regenerated. Exclude only `.DS_Store`, transient `agent/.lock` and
`agent/tmp` scratch; never exclude gallery assets as “generated files”.

Back up the operator's private root pointer, both account references and signed
releases in a **separate private configuration set**. Keep any backup password or
recovery key separately recoverable by the owner/operator; do not store the sole
key inside the repository it unlocks. No private data or credentials go in Git.

## Required behaviour of the future runner

- Resolve the explicit active root; validate root ID/schema/mode. A missing root,
  settings, required data directory or unexpectedly large file-count drop is an
  alert, never an instruction to initialize an empty system or replace older backups.
- In Finder, choose **Keep Downloaded** for the shared root and confirm sync status.
  Cloud placeholders are not backed-up photo bytes. Read/hash every included file
  with a bounded hydration timeout. Report the exact missing file and fail that
  run as incomplete; preserve the last verified snapshot. See [Apple's download
  states](https://support.apple.com/en-gb/guide/mac-help/mchlc994344b/mac) and
  [Keep Downloaded](https://support.apple.com/en-euro/guide/mac-help/mchl1a02d711/27/mac/27).
- For the first baseline, migrations and recovery checkpoints, stop both writers
  and wait for sync. For routine runs, hold the Mac helper lock and require stable
  before/after file inventories and hashes; phone writers do not honour that lock.
  Detect concurrent changes, retry a bounded number of times, then report failure.
  A successful copy alone does not prove a consistent operational snapshot.
- Write a new snapshot and manifest with UTC/India timestamps, source root identity,
  per-file byte counts and SHA-256 values. Verify copies before marking complete.
  Never overwrite the only prior good version. Track last verified full success
  outside the shared root; report incomplete files and stale-backup age.
- Suggested retention: 48 hourly, 30 daily, 12 weekly, 12 monthly snapshots,
  adjusted after real volume is measured. Alert if the last verified snapshot is
  older than 24 hours. Keep deletion history across snapshots; use snapshot
  retention rather than a synchronizing `--delete` mirror.
- Restrict repository deletion/pruning to the operator's maintenance credentials;
  the client should not be able to delete backups through Files. Consider remote
  retention protection after checking compatibility with the chosen backend.
  Run retention only after a verified backup and with a reviewed policy.

## Restore acceptance before claiming backup is active

1. Take a complete baseline with manifest/hashes and retain its success receipt.
2. Restore into a private non-iCloud test directory, never directly over production.
3. In that isolated copy, simulate a missing row, one original image, an entire
   per-SKU gallery and the full root. Restore each from an earlier snapshot and
   verify byte hashes, source count, cover/media linkage and retained approvals.
4. Run the register reader/queue with an explicit test root. Compare row counts,
   prices, statuses, stock, SKU starts, transaction states and material/weight values
   with the baseline. Do not run Shopify writes during the drill.
5. Exercise an interrupted snapshot/cloud-only file and confirm it does not advance
   the last-good timestamp. Confirm older snapshots survive a source deletion.
6. Recover backup access/key from the separately stored instructions. Record actual
   results and repeat a selective restore monthly and a full-root drill quarterly.

For a real incident, stop writers first and follow [Recovery](recovery.md). Review
current Shopify state before replaying any operation: restoring an old job must
not duplicate a listing, reuse a stale approval or reset inventory after a sale.

## Implementation tracking

- [x] Document current-root creation, complete data scope and recovery procedure.
- [x] Record layered recommendation, hydration guards, retention and restore tests.
- [ ] Choose backup disk/remote provider, private owner and recovery-key custodians.
- [ ] Implement bounded snapshots, integrity verification, scheduling and alerts.
- [ ] Complete the first real baseline and isolated deletion/restore drill.
- [ ] Enable retention only after restore acceptance; record recurring ownership.

Apple documents that owner deletion removes a shared item for participants, and
that deleting an item *inside* a shared folder with change access deletes it for
everyone. Eligible deleted files can be recovered for 30 days, but permanently
removed files cannot. This is why the backup must remain outside the shared
working folder. [Shared deletion](https://support.apple.com/en-gb/guide/icloud/mm532b789536/icloud),
[file recovery](https://support.apple.com/en-qa/guide/icloud/mmae56ea1ca5/icloud).
