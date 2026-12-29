#!/usr/bin/env python3
"""Compact read-only queue/resume context and private Shopify evidence capture.

Never writes the shared Register, calls Shopify or infers image approval.
"""
import argparse
from collections import Counter
import hashlib
import json
from pathlib import Path
import re
import sys

REPO = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(REPO / "product-ops/build"))
from gallery_ops import Gallery
from operations_config import operations_root
from register_ops import Register, RegisterError, initial_quantity
from listing_material import listing_material


def workdir(row, processing=None):
    identity = hashlib.sha256((row["sku"] + "\n" + row["submittedAt"]).encode()).hexdigest()[:12]
    return Path(processing or REPO / "product-ops/local/processing") / (row["sku"].lower() + "-" + identity)


def queue_context(register, details=False):
    queue = register.queue()
    blocked, eligible = [], []
    for snapshot in queue["products"]:
        row, job = snapshot["row"], snapshot["job"] or {}
        item = {"sku": row["sku"], "status": row["productStatus"], "stage": job.get("stage")}
        if "colourGroup" in row:
            item.update(colour=row["colour"], otherColours=[f"{o['sku']} {o['colour']} {o['status']}" for o in snapshot["otherColours"]])
        if job.get("stage") == "blocked":
            blocked.append({**item, "reason": job.get("lastError", "")})
        else:
            eligible.append(item)
    holds = [{"sku": s["row"]["sku"], "reason": (s["job"] or {}).get("lastError", "")}
             for s in queue["heldProducts"]]
    result = {"eligibleCount": len(eligible), "eligible": eligible,
              "blockedCount": len(blocked), "blockedByCategory": dict(Counter(x["sku"].split("-")[1] for x in blocked)),
              "heldCount": len(holds), "heldSkus": [x["sku"] for x in holds],
              "pendingTransactions": queue["pendingTransactions"],
              "pendingStockRequests": queue["pendingStockRequests"], "problems": queue["problems"]}
    if details:
        result.update(blocked=blocked, held=holds)
    return result


def current_context(register, sku, processing=None):
    snapshot = register.snapshot(sku)
    row, job = snapshot["row"], snapshot["job"] or {}
    folder = workdir(row, processing)
    result = {"row": row, "rowSha256": snapshot["sha256"], "shippingWeight": snapshot["shippingWeight"],
              "workdir": str(folder), "job": job}
    if "otherColours" in snapshot:
        result["otherColours"] = snapshot["otherColours"]
    # Do not hydrate irrelevant originals for a known identity block or manual hold.
    if job.get("stage") == "blocked" or job.get("manualHold"):
        return {**result, "nextAction": "blocked; explicit resolution required"}
    fabric, components = listing_material(sku.upper(), row.get("material"))
    result.update(initialQuantity=initial_quantity(row), listingMaterial=fabric, includedComponents=components)
    inspected = Gallery(register.root).inspect(sku)
    manifest = inspected["manifest"] or {}
    sources = inspected.get("sourceFiles", [])
    complete = bool(sources) and manifest.get("state") == "complete" and manifest.get("verification") in {"confirmed", "client_confirmed"} and len(sources) == manifest.get("expectedCount") == manifest.get("savedCount")
    source_revision = manifest.get("sourceRevision", manifest.get("revision"))
    result["gallery"] = {"sha256": inspected["sha256"], "sourceRevision": source_revision,
                         "complete": complete, "state": manifest.get("state"),
                         "verification": manifest.get("verification"), "sourceFiles": sources,
                         "sourceHashes": inspected.get("sourceHashes", []),
                         "imageApproval": manifest.get("imageApproval"), "cover": manifest.get("cover")}
    review_path = folder / "image-review.json"
    if review_path.exists():
        review = json.loads(review_path.read_text())
        images = review.get("orderedImages", [])
        current = (review.get("sku") == row["sku"] and review.get("submittedAt") == row["submittedAt"]
                   and complete and review.get("sourceGalleryRevision") == source_revision
                   and review.get("sourceGalleryHashes") == inspected.get("sourceHashes"))
        bytes_match = bool(images)
        for image in images:
            path = Path(image.get("localPath", ""))
            bytes_match = bytes_match and path.is_file() and hashlib.sha256(path.read_bytes()).hexdigest() == image.get("sha256")
        result["review"] = {"path": str(review_path), "status": review.get("status"),
                            "sourceBindingsCurrent": current, "generatedBytesMatch": bytes_match,
                            "images": [{k: image.get(k) for k in ("view", "localPath", "sha256", "fileId", "size")} for image in images],
                            "approval": review.get("approval")}
        # These checks are evidence summaries, never permission to publish.
    result["nextAction"] = ("verify LIVE state; do not restock" if row["productStatus"] == "LIVE" else
                            "repair source gallery" if not complete else
                            "resume saved stage; verify actual Shopify state before writes")
    return result


def api_errors(value):
    errors = []
    if isinstance(value, dict):
        if value.get("isError"):
            errors.append({"path": "tool", "message": "Tool reported an error; inspect saved evidence"})
        for key, child in value.items():
            if key in {"errors", "userErrors", "mediaUserErrors"} and child:
                errors.append({"path": key, "details": child})
            elif isinstance(child, (dict, list)):
                errors.extend(api_errors(child))
    elif isinstance(value, list):
        for child in value:
            errors.extend(api_errors(child))
    return errors


def record_evidence(register, sku, name, payload, processing=None):
    if not re.fullmatch(r"[a-z0-9][a-z0-9_-]{0,79}\.json", name):
        raise ValueError("Use a plain evidence filename ending in .json")
    if not isinstance(payload, dict):
        raise ValueError("Evidence must be an actual JSON tool response object")
    folder = workdir(register.snapshot(sku)["row"], processing)
    folder.mkdir(parents=True, exist_ok=True)
    path = folder / name
    # Preserve retries too, including partial successes and failed responses.
    if path.exists():
        suffix = hashlib.sha256(path.read_bytes()).hexdigest()[:16]
        previous = folder / (path.stem + "-previous-" + suffix + ".json")
        if not previous.exists():
            previous.write_bytes(path.read_bytes())
    path.write_text(json.dumps(payload, indent=2, ensure_ascii=False) + "\n")
    errors = api_errors(payload)
    return {"ok": not errors, "evidencePath": str(path), "errors": errors}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=["queue", "current", "record"])
    parser.add_argument("--root", default=operations_root())
    parser.add_argument("--sku")
    parser.add_argument("--details", action="store_true")
    parser.add_argument("--name")
    parser.add_argument("--json", help="Actual tool JSON; omit to read it from stdin")
    args = parser.parse_args()
    try:
        register = Register(args.root)
        if args.action == "queue":
            result = queue_context(register, args.details)
        elif not args.sku:
            parser.error("--sku is required")
        elif args.action == "current":
            result = current_context(register, args.sku)
        else:
            if not args.name:
                parser.error("record requires --name")
            result = record_evidence(register, args.sku, args.name, json.loads(args.json if args.json is not None else sys.stdin.read()))
        print(json.dumps(result, ensure_ascii=False, separators=(",", ":")))
        if result.get("ok") is False:
            return 1
    except (OSError, ValueError, RegisterError) as error:
        parser.exit(1, str(error) + "\n")
    return 0


if __name__ == "__main__":
    sys.exit(main())
