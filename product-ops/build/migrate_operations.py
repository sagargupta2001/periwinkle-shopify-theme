#!/usr/bin/env python3
"""Create a hash-verified migration snapshot without switching the live root.

Stage only while both people have stopped writers. A later check compares the
source again; a snapshot is never evidence that an installed phone has switched.
"""
import argparse
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timezone
import json
import os
import re
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import uuid

from operations_config import BUILD, CATEGORIES, MINIMUM_BUILD, OPERATOR_BUILD, ROOT_ID, ROOT_NAME, SCHEMA_VERSION, ROOT_CONFIG

PROGRESS = None


def write_json(path, value):
    """Replace cloud metadata atomically; do not rewrite a copied legacy inode."""
    path = Path(path)
    with tempfile.NamedTemporaryFile(dir=path.parent, delete=False) as file:
        temporary = Path(file.name)
        file.write((json.dumps(value, indent=2) + "\n").encode())
        file.flush()
        os.fsync(file.fileno())
    try:
        os.replace(temporary, path)
    finally:
        temporary.unlink(missing_ok=True)

def sha(path):
    if PROGRESS is not None:
        PROGRESS.parent.mkdir(parents=True, exist_ok=True)
        PROGRESS.write_text(str(path))
    # A separate reader can be killed even when cloud hydration blocks a read.
    code = "import hashlib,sys; h=hashlib.sha256(); f=open(sys.argv[1],'rb');\nfor b in iter(lambda:f.read(1048576),b''):h.update(b)\nprint(h.hexdigest())"
    try:
        result = subprocess.run([sys.executable, "-c", code, str(path)], capture_output=True, text=True, timeout=15, check=True)
        return result.stdout.strip()
    except subprocess.TimeoutExpired as error:
        raise ValueError("iCloud file did not download within 15 seconds. Open it in Files/Finder and retry: " + str(path)) from error
    except subprocess.CalledProcessError as error:
        raise ValueError("Cannot read source file: " + str(path)) from error


def inventory(root):
    root = Path(root).resolve()
    files, candidates = {}, []
    for path in sorted(root.rglob("*")):
        relative = path.relative_to(root).as_posix()
        if path.is_symlink():
            raise ValueError("Resolve symlinks before migration: " + relative)
        if path.name.endswith(".icloud"):
            raise ValueError("Download all iCloud files first: " + relative)
        if not path.is_file() or path.name == ".DS_Store" or relative == "agent/.lock":
            continue
        candidates.append((relative, path))
    # Independent reads can otherwise make a large iCloud tree needlessly slow.
    with ThreadPoolExecutor(max_workers=8) as pool:
        hashes = pool.map(sha, [path for _, path in candidates])
        for (relative, _), digest in zip(candidates, hashes):
            files[relative] = digest
    return files


def stage(source, target, backup, *, previous=None):
    source, target, backup = (Path(p).expanduser().resolve() for p in (source, target, backup))
    for a, b in ((source, target), (source, backup), (target, backup)):
        if a == b or a.is_relative_to(b) or b.is_relative_to(a):
            raise ValueError("Source, destination and backup must be separate directories")
    if target.name != ROOT_NAME:
        raise ValueError("Choose the actual shared Periwinkle Operations directory")
    for name in ("products", "register", "log"):
        if not (source / name).is_dir():
            raise ValueError("Incomplete source operations folder: " + name)
    for path in (source / "agent/transactions").glob("*.json"):
        if json.loads(path.read_text()).get("state") == "pending":
            raise ValueError("Recover pending agent transactions before migration")
    before = inventory(source)
    if previous is not None:
        if previous.get("source") != str(source) or previous.get("target") != str(target):
            raise ValueError("Refresh receipt belongs to a different migration")
        verify_target(previous)
        if json.loads((target / "settings.json").read_text()).get("mode") != "staging":
            raise ValueError("Only an inactive staged snapshot can be refreshed")
    prepared = previous.get("preparedGalleryHashes", {}) if previous else {}
    for name in prepared:
        if before.get(name) != previous["sourceHashes"].get(name):
            raise ValueError("Source and prepared gallery both changed; reconcile: " + name)
    if backup.exists() and any(backup.iterdir()):
        raise ValueError("Choose a new empty private backup directory")
    # Never overwrite a target's independently edited record, even on retry.
    for name, digest in before.items():
        out = target / name
        if out.exists() and sha(out) != digest and not (previous and previous["targetHashes"].get(name) == sha(out)):
            raise ValueError("Destination differs; reconcile before retrying: " + name)
    backup.mkdir(parents=True, exist_ok=True)
    for name, digest in before.items():
        out = backup / name
        out.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(source / name, out)
        if sha(out) != digest:
            raise ValueError("Backup hash differs: " + name)
    if inventory(source) != before:
        raise ValueError("Source changed during backup; stop writers and start a fresh snapshot")
    target.mkdir(parents=True, exist_ok=True)
    if previous is not None:
        verify_target(previous)
        # Keep target versions before refreshing changed/deleted source records.
        # These are inactive copies; the original live folder is never edited.
        archive = target / "migration" / ("before-refresh-" + previous["id"])
        for name, old_hash in previous["targetHashes"].items():
            if name in prepared or name not in previous["sourceHashes"] or before.get(name) == old_hash:
                continue
            out = target / name
            archived = archive / name
            archived.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(out, archived)
            if sha(archived) != old_hash:
                raise ValueError("Refresh archive differs: " + name)
            if name not in before:
                out.unlink()
    for name, digest in before.items():
        if name in prepared:
            continue
        out = target / name
        out.parent.mkdir(parents=True, exist_ok=True)
        if not out.exists() or sha(out) != digest:
            shutil.copy2(backup / name, out)
        if sha(out) != digest:
            raise ValueError("Destination hash differs: " + name)
    # The original settings remain in the private backup and a shared receipt.
    receipt_dir = target / "migration"
    receipt_dir.mkdir(exist_ok=True)
    (receipt_dir / "legacy-settings.json").write_bytes((backup / "settings.json").read_bytes())
    settings = json.loads((backup / "settings.json").read_text())
    settings.update(schemaVersion=SCHEMA_VERSION, rootId=ROOT_ID, minimumShortcutBuild=MINIMUM_BUILD, mode="staging")
    write_json(target / "settings.json", settings)
    starts = json.loads((backup / "sku-start.json").read_text())
    for _, code in CATEGORIES:
        starts.setdefault(code, 0)
    write_json(target / "sku-start.json", starts)
    for folder in ("galleries", "gallery-assets", "gallery-history", "views", "agent/tmp"):
        (target / folder).mkdir(parents=True, exist_ok=True)
    if inventory(source) != before:
        raise ValueError("Source changed during copy; staged destination is not ready for cutover")
    receipt = {"version": 1, "id": uuid.uuid4().hex, "state": "staged_not_active", "rootId": ROOT_ID,
               "createdAt": datetime.now(timezone.utc).isoformat(), "source": str(source), "target": str(target),
               "backup": str(backup), "sourceHashes": before,
               "targetHashes": {k: v for k, v in inventory(target).items()
                                if k != "migration/snapshot.json" and not k.startswith("testing/build-22/")},
               "fileCount": len(before), "phoneTests": "pending", "newFolderReferences": "pending"}
    if prepared:
        receipt["preparedGalleryHashes"] = prepared
    write_json(receipt_dir / "snapshot.json", receipt)
    return receipt


def reconcile_preparation(receipt, backup):
    """Explicitly retain operator photo preparation without accepting row drift.

    The prior receipt remains in a private backup. Activation stays strict;
    preparation must be reconciled, then refreshed before cutover.
    """
    source, target, backup = Path(receipt["source"]), Path(receipt["target"]), Path(backup).resolve()
    if json.loads((target / "settings.json").read_text()).get("mode") != "staging":
        raise ValueError("Only staged photo preparation can be reconciled")
    if any(backup == p.resolve() or backup.is_relative_to(p.resolve()) or p.resolve().is_relative_to(backup)
           for p in (source, target)):
        raise ValueError("Use a separate private preparation backup")
    if backup.exists():
        raise ValueError("Choose a new private preparation backup")
    actual, old = inventory(target), receipt["targetHashes"]
    source_now = inventory(source)
    changes = {name for name in set(actual) | set(old) if actual.get(name) != old.get(name)}
    changes.discard("migration/snapshot.json")
    changes = {n for n in changes if not n.startswith("testing/build-22/")}
    prepared = dict(receipt.get("preparedGalleryHashes", {}))
    skus = set()
    for name in changes:
        if name.startswith(("Shortcut Exchange/", "Product Photo Inbox/")) and name in actual:
            if name in source_now:
                raise ValueError("Handoff path also exists in source: " + name)
            continue
        if name.startswith("shortcuts/client-build-20/") and name not in actual and name not in source_now:
            continue
        match = re.fullmatch(r"(?:galleries/(pbs-[a-z]{3}-[0-9]{3,})\.json|(?:gallery-assets|gallery-history)/(pbs-[a-z]{3}-[0-9]{3,})/.+)", name)
        if not match or name not in actual:
            raise ValueError("Unapproved staged change: " + name)
        if name.startswith(("gallery-assets/", "gallery-history/")) and name in old:
            raise ValueError("Immutable prepared file changed: " + name)
        if source_now.get(name) != receipt["sourceHashes"].get(name):
            raise ValueError("Source also changed prepared path: " + name)
        skus.add(match.group(1) or match.group(2))
        prepared[name] = actual[name]
    for key in skus:
        def current_row(root):
            rows = [json.loads(p.read_text()) for status in ("NEW", "IN_PROGRESS", "READY_TO_PUBLISH", "LIVE")
                    if (p := root / f"register/{status}/{key}.json").exists()]
            if len(rows) != 1 or rows[0].get("sku", "").lower() != key or not rows[0].get("submittedAt"):
                raise ValueError("Prepared SKU needs one current submission: " + key)
            return rows[0]
        row, original = current_row(target), current_row(source)
        if row["submittedAt"] != original["submittedAt"]:
            raise ValueError("Prepared submission changed in source: " + key)
        manifest_file = target / f"galleries/{key}.json"
        if not manifest_file.exists():
            # An interrupted copy can leave unreferenced originals. Preserve them
            # without treating them as a complete gallery.
            continue
        g = json.loads(manifest_file.read_text())
        if g.get("version") != 2 or g.get("sku") != row["sku"] or g.get("submittedAt") != row["submittedAt"]:
            raise ValueError("Prepared gallery identity differs: " + key)
        sources = g.get("sources", [])
        if g.get("cover") is not None or g.get("generated") or g.get("imageApproval") != "pending":
            if g.get("generated") or g.get("imageApproval") != "approved":
                raise ValueError("Prepared sources cannot assert generated approval: " + key)
            from gallery_ops import validate_existing_cover
            validate_existing_cover(target, key, g, row, actual)
        if g.get("savedCount") != len(sources) or g.get("expectedCount") != len(sources):
            raise ValueError("Prepared gallery count differs: " + key)
        for item in sources:
            path = item.get("path", "")
            if not path.startswith(f"gallery-assets/{key}/") or ".." in Path(path).parts or path not in actual:
                raise ValueError("Prepared source path is unavailable: " + path)
            if item.get("sha256") and item["sha256"] != actual[path]:
                raise ValueError("Prepared source hash differs: " + path)
    backup.mkdir(parents=True)
    (backup / "previous-receipt.json").write_text(json.dumps(receipt, indent=2) + "\n")
    for name in changes:
        if name not in actual:
            continue
        out = backup / "files" / name
        out.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(target / name, out)
        if sha(out) != actual[name]:
            raise ValueError("Preparation backup differs: " + name)
    if inventory(target) != actual or inventory(source) != source_now:
        raise ValueError("Files changed during preparation reconciliation; retry from a new backup")
    updated = {**receipt, "targetHashes": {n: h for n, h in actual.items()
               if n != "migration/snapshot.json" and not n.startswith("testing/build-22/")},
               "preparedGalleryHashes": prepared,
               "preparationReconciliation": {"backup": str(backup), "paths": sorted(changes)}}
    write_json(target / "migration/snapshot.json", updated)
    return updated


def verify_target(receipt):
    actual = inventory(Path(receipt["target"]))
    unexpected = {name for name in set(actual) - set(receipt["targetHashes"]) - {"migration/snapshot.json"}
                  if not name.startswith("testing/build-22/")}
    if unexpected:
        raise ValueError("New staged files appeared; reconcile before cutover: " + ", ".join(sorted(unexpected)))
    for name, expected in receipt["targetHashes"].items():
        if actual.get(name) != expected:
            raise ValueError("Staged file changed: " + name)


def verify(receipt):
    if inventory(Path(receipt["source"])) != receipt["sourceHashes"]:
        raise ValueError("Old root changed since snapshot; refresh before switching")
    verify_target(receipt)
    return {"verified": True, "state": "staged_not_active", "fileCount": receipt["fileCount"]}


def activate(receipt, phone_tests, client_reference, operator_reference):
    """Explicit cutover only, guarded by real two-account evidence and new bindings."""
    from build import read_folder_reference
    verify(receipt)
    if (phone_tests.get("migrationId") != receipt["id"]
            or phone_tests.get("clientBuild") != BUILD or phone_tests.get("operatorBuild") != OPERATOR_BUILD
            or not all(phone_tests.get(k) is True for k in
                       ("writersStopped", "clientToOperator", "operatorToClient", "oldShortcutsRetired"))):
        raise ValueError("Cutover needs recorded two-account phone tests and old-writer retirement")
    references = [read_folder_reference(str(p)) for p in (client_reference, operator_reference)]
    if references[0] == references[1]:
        raise ValueError("Client and Operator need separate account-specific references")
    for reference in references:
        if reference.get("filename") != ROOT_NAME:
            raise ValueError("Folder reference still targets the old folder")
    target = Path(receipt["target"])
    settings = json.loads((target / "settings.json").read_text())
    if settings.get("mode") != "staging":
        raise ValueError("Only a staged root can be activated")
    settings["mode"] = "active"
    ROOT_CONFIG.parent.mkdir(parents=True, exist_ok=True)
    old_pointer = ROOT_CONFIG.read_bytes() if ROOT_CONFIG.exists() else None

    def atomic_json(path, value):
        with tempfile.NamedTemporaryFile(dir=path.parent, delete=False) as file:
            temporary = Path(file.name)
            file.write((json.dumps(value, indent=2) + "\n").encode())
            file.flush()
            os.fsync(file.fileno())
        try:
            os.replace(temporary, path)
        finally:
            temporary.unlink(missing_ok=True)

    # Until the destination becomes active, both role and Mac writer guards stop.
    atomic_json(ROOT_CONFIG, {"rootId": ROOT_ID, "activeRoot": str(target), "migrationId": receipt["id"]})
    try:
        atomic_json(target / "settings.json", settings)
    except OSError:
        if old_pointer is None:
            ROOT_CONFIG.unlink()
        else:
            atomic_json(ROOT_CONFIG, json.loads(old_pointer))
        raise
    return {"activeRoot": str(target), "migrationId": receipt["id"]}


def main():
    global PROGRESS
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=["stage", "refresh", "verify", "activate", "reconcile-preparation"])
    parser.add_argument("--source", type=Path)
    parser.add_argument("--target", type=Path)
    parser.add_argument("--backup", type=Path)
    parser.add_argument("--receipt", type=Path)
    parser.add_argument("--phone-tests", type=Path)
    parser.add_argument("--client-reference", type=Path)
    parser.add_argument("--operator-reference", type=Path)
    parser.add_argument("--progress", type=Path, help="private diagnostic file with the current path")
    args = parser.parse_args()
    PROGRESS = args.progress
    try:
        if args.action in {"stage", "refresh"}:
            previous = json.loads(args.receipt.read_text()) if args.action == "refresh" else None
            result = stage(args.source, args.target, args.backup, previous=previous)
            print(json.dumps({key: result[key] for key in ("id", "state", "fileCount", "target", "backup")}))
        else:
            receipt = json.loads(args.receipt.read_text())
            if args.action == "reconcile-preparation":
                updated = reconcile_preparation(receipt, args.backup)
                result = {"state": "preparation_preserved_not_active", "backup": str(args.backup),
                          "preparedFiles": len(updated.get("preparedGalleryHashes", {}))}
            else:
                result = verify(receipt) if args.action == "verify" else activate(
                    receipt, json.loads(args.phone_tests.read_text()), args.client_reference, args.operator_reference)
            print(json.dumps(result))
    except (OSError, ValueError) as error:
        parser.exit(1, str(error) + "\n")


if __name__ == "__main__":
    main()
