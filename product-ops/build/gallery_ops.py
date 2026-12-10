#!/usr/bin/env python3
"""Durable galleries: inspect, import/append/remove originals, attach reviewed media.

All mutations require a fresh row and gallery fingerprint. Original bytes and old
manifests are retained. This tool never decides which physical product a photo is.
"""
import argparse
from datetime import datetime, timezone
import json
from pathlib import Path
import re
import sys
import uuid

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / ".claude/skills/add-products"))
from register_ops import Register, RegisterError, digest, encoded
from operations_config import operations_root

EXTENSIONS = {"JPEG": "jpg", "PNG": "png", "WEBP": "webp", "TIFF": "tiff", "HEIF": "heic"}


def validate_existing_cover(root, key, gallery, row, hashes):
    """Validate the archived Shopify read and bytes of a migrated cover."""
    approval = gallery.get("approval", {})
    path = approval.get("verificationPath", "")
    cover = gallery.get("cover") or {}
    asset = cover.get("path", "")
    if (approval.get("scope") != "existing_shopify_cover" or not approval.get("wording")
            or not path.startswith(f"gallery-history/{key}/") or ".." in Path(path).parts
            or path not in hashes or not asset.startswith(f"gallery-assets/{key}/") or asset not in hashes):
        raise ValueError("Existing cover needs verified provenance and durable bytes: " + key)
    proof = json.loads((Path(root) / path).read_text())
    product = proof.get("product", {})
    featured = product.get("featuredMedia") or {}
    if (row.get("productStatus") != "LIVE" or product.get("status") != "ACTIVE"
            or product.get("variants", {}).get("pageInfo", {}).get("hasNextPage") is not False
            or [v.get("sku") for v in product.get("variants", {}).get("nodes", [])] != [row["sku"]]
            or row.get("shopifyUrl") != "https://periwinklebysherry.com/products/" + product.get("handle", "")
            or proof.get("sku") != row["sku"] or proof.get("submittedAt") != row["submittedAt"]
            or proof.get("sourceGalleryRevision") != gallery.get("sourceRevision", gallery.get("revision"))
            or proof.get("sourceHashes") != [hashes.get(s.get("path")) for s in gallery.get("sources", [])]
            or proof.get("coverSha256") != hashes[asset] or cover.get("sha256") != hashes[asset]
            or featured.get("id") != cover.get("mediaId") or featured.get("status") != "READY"):
        raise ValueError("Existing cover verification differs: " + key)


class Gallery:
    def __init__(self, root, *, preparation=False):
        self.register = Register(root)
        self.preparation = preparation

    def inspect(self, sku):
        sku = sku.upper()
        key = self.register.key(sku)
        path = self.register.path(f"galleries/{key}.json")
        if not path.exists():
            return {"manifest": None, "sha256": "missing"}
        raw = path.read_bytes()
        value = json.loads(raw)
        row = self.register.snapshot(sku)["row"]
        if value.get("sku") != row["sku"] or value.get("submittedAt") != row["submittedAt"]:
            raise RegisterError("Gallery belongs to another submission; reconcile it explicitly")
        files = [self.file(sku, item) for item in value.get("sources", [])]
        return {"manifest": value, "sha256": digest(raw),
                "sourceFiles": [str(file.resolve()) for file in files],
                "sourceHashes": [digest(file.read_bytes()) for file in files]}

    def asset(self, sku, file):
        from PIL import Image
        data = Path(file).read_bytes()
        with Image.open(file) as image:
            kind = image.format
            image.verify()
        if kind not in EXTENSIONS:
            raise ValueError("Unsupported image format; keep HEIC originals on the phone or install a verified HEIF decoder")
        sha = digest(data)
        relative = f"gallery-assets/{self.register.key(sku)}/{sha}.{EXTENSIONS[kind]}"
        self.register.immutable(relative, data)
        return {"assetId": sha, "path": relative, "sha256": sha}

    def file(self, sku, asset):
        relative = asset.get("path", "")
        prefix = f"gallery-assets/{self.register.key(sku)}/"
        if (not isinstance(relative, str) or not relative.startswith(prefix)
                or any(part in (".", "..") for part in relative.split("/"))):
            raise RegisterError("Asset must stay inside this SKU's gallery")
        path = self.register.path(relative)
        if not path.is_file():
            raise RegisterError("Gallery asset is unavailable: " + relative)
        if asset.get("sha256") and digest(path.read_bytes()) != asset["sha256"]:
            raise RegisterError("Gallery asset changed: " + relative)
        return path

    def duplicate_owners(self, sku, sources):
        sku = sku.upper()
        hashes = {digest(self.file(sku, item).read_bytes()) for item in sources}
        owners = set()
        for path in self.register.path("galleries").glob("*.json"):
            other = json.loads(path.read_text())
            if other.get("sku") == sku:
                continue
            other_key = self.register.key(other["sku"])
            active = [self.register.json(f"register/{status}/{other_key}.json")
                      for status in ("NEW", "IN_PROGRESS", "READY_TO_PUBLISH", "LIVE")
                      if self.register.path(f"register/{status}/{other_key}.json").exists()]
            identity_matches = lambda row: row.get("sku") == other["sku"] and row.get("submittedAt") == other.get("submittedAt")
            if not any(identity_matches(row) for row in active):
                cancelled = self.register.path("register/_cancelled")
                if any(identity_matches(json.loads(p.read_text())) for p in cancelled.glob(f"*/{other_key}.json")):
                    # An explicitly cancelled assignment is retained as history,
                    # not an active owner preventing a corrected SKU submission.
                    continue
            for item in other.get("sources", []):
                actual = digest(self.file(other["sku"], item).read_bytes())
                if actual in hashes:
                    owners.add(other["sku"])
        return sorted(owners)

    def save(self, sku, value, previous, reason, actor):
        if not actor.strip() or not reason.strip():
            raise RegisterError("Record who verified the physical piece and why the gallery changed")
        revision = uuid.uuid4().hex
        value = {**value, "revision": revision, "updatedAt": datetime.now(timezone.utc).isoformat(),
                 "actor": actor, "reason": reason}
        key = self.register.key(sku)
        if previous["manifest"]:
            self.register.immutable(f"gallery-history/{key}/{revision}-previous.json", encoded(previous["manifest"]))
        self.register.immutable(f"gallery-history/{key}/{revision}.json", encoded(value))
        # A phone does not honor the Mac lock. Compare again immediately before commit.
        if self.inspect(sku)["sha256"] != previous["sha256"]:
            raise RegisterError("Gallery changed during the operation; reread before retrying")
        self.register.atomic(f"galleries/{key}.json", encoded(value))
        return self.inspect(sku)

    def sources(self, sku, expected_row, expected_gallery, files, *, actor, reason,
                append=False, remove=()):
        sku = sku.upper()
        with self.register.lock(staged_gallery_preparation=self.preparation):
            snapshot = self.register.snapshot(sku)
            self.register.assert_fresh(snapshot, expected_row)
            previous = self.inspect(sku)
            if previous["sha256"] != expected_gallery:
                raise RegisterError("Gallery changed; reread before continuing")
            old = previous["manifest"] or {}
            items = list(old.get("sources", [])) if append or remove else []
            unknown = set(remove) - {item["assetId"] for item in items}
            if unknown:
                raise RegisterError("Cannot remove an asset outside the current source gallery")
            items = [item for item in items if item["assetId"] not in remove]
            items += [self.asset(sku, file) for file in files]
            if not items and not remove:
                raise RegisterError("A verified gallery needs at least one source")
            hashes = [digest(self.file(sku, item).read_bytes()) for item in items]
            if len(hashes) != len(set(hashes)):
                raise RegisterError("The source selection contains duplicate photos; review before saving")
            owners = self.duplicate_owners(sku, items)
            if owners:
                raise RegisterError("Source photo is already assigned to: " + ", ".join(owners))
            value = {"version": 2, "sku": snapshot["row"]["sku"], "submittedAt": snapshot["row"]["submittedAt"],
                     "state": "complete" if items else "pending", "verification": "confirmed" if items else "awaiting_sources", "source": "operator",
                     "sources": items, "expectedCount": len(items), "savedCount": len(items),
                     "generated": [], "cover": None, "imageApproval": "pending"}
            if append and not remove and files and old.get("cover"):
                # Keep the recognition cover while the expanded source set
                # awaits a new generated-image review.
                self.file(sku, old["cover"])
                value.update(cover=old["cover"], coverState="retained_pending_review")
            self.register.assert_fresh(snapshot, expected_row)
            return self.save(sku, value, previous, reason, actor)

    def existing_cover(self, sku, expected_row, expected_gallery, product, file, *, actor, wording):
        """Copy a LIVE product's current featured media; approve that cover only."""
        sku = sku.upper()
        if not wording.strip():
            raise RegisterError("Record the request to link the existing cover")
        with self.register.lock(staged_gallery_preparation=self.preparation):
            snapshot = self.register.snapshot(sku)
            self.register.assert_fresh(snapshot, expected_row)
            previous = self.inspect(sku)
            source = previous["manifest"]
            if previous["sha256"] != expected_gallery or not source or source.get("state") != "complete" or not source.get("sources"):
                raise RegisterError("A fresh complete source gallery is required")
            row = snapshot["row"]
            featured = product.get("featuredMedia") or {}
            variants = product.get("variants", {})
            if (row.get("productStatus") != "LIVE" or product.get("status") != "ACTIVE"
                    or variants.get("pageInfo", {}).get("hasNextPage") is not False
                    or [v.get("sku") for v in variants.get("nodes", [])] != [sku]
                    or row.get("shopifyUrl") != "https://periwinklebysherry.com/products/" + product.get("handle", "")
                    or not re.fullmatch(r"gid://shopify/Product/[0-9]+", product.get("id", ""))
                    or not re.fullmatch(r"gid://shopify/MediaImage/[0-9]+", featured.get("id", ""))
                    or featured.get("status") != "READY" or not featured.get("image", {}).get("url")):
                raise RegisterError("Current LIVE product and featured-media verification differs")
            asset = {**self.asset(sku, file), "mediaId": featured["id"], "view": "hero"}
            source_revision = source.get("sourceRevision", source["revision"])
            proof = {"sku": sku, "submittedAt": row["submittedAt"], "sourceGalleryRevision": source_revision,
                     "sourceHashes": previous["sourceHashes"], "coverSha256": asset["sha256"],
                     "checkedAt": datetime.now(timezone.utc).isoformat(), "product": product}
            proof_path = f"gallery-history/{self.register.key(sku)}/{uuid.uuid4().hex}-shopify-cover.json"
            self.register.immutable(proof_path, encoded(proof))
            approval = {"scope": "existing_shopify_cover", "recordedAt": proof["checkedAt"], "wording": wording,
                        "source": "user request to link existing LIVE featured media", "verificationPath": proof_path}
            self.register.assert_fresh(snapshot, expected_row)
            return self.save(sku, {**source, "sourceRevision": source_revision,
                             "sources": [{**item, "sha256": sha} for item, sha in zip(source["sources"], previous["sourceHashes"])],
                             "generated": [], "cover": asset, "coverState": "current", "imageApproval": "approved", "approval": approval},
                             previous, "existing Shopify featured cover linked; no listing changes", actor)

    def generated(self, sku, expected_row, expected_gallery, review, *, actor):
        sku = sku.upper()
        with self.register.lock():
            snapshot = self.register.snapshot(sku)
            self.register.assert_fresh(snapshot, expected_row)
            previous = self.inspect(sku)
            source = previous["manifest"]
            if previous["sha256"] != expected_gallery or not source or source.get("state") != "complete":
                raise RegisterError("A fresh complete source gallery is required")
            source_revision = source.get("sourceRevision", source["revision"])
            if (review.get("sku") != sku or review.get("submittedAt") != snapshot["row"]["submittedAt"]
                    or review.get("sourceGalleryRevision") != source_revision):
                raise RegisterError("Image review is not bound to this submission and current source revision")
            if review.get("sourceGalleryHashes") != previous["sourceHashes"]:
                raise RegisterError("Source photo bytes differ from the generation review")
            images = review.get("orderedImages", [])
            if not images or images[0].get("view") != "hero" or review.get("status") not in {"pending", "approved"}:
                raise RegisterError("A reviewed ordered gallery must begin with its hero")
            if sku.split("-")[1] == "SAR" and [item.get("view") for item in images] != ["hero", "side", "back", "detail"]:
                raise RegisterError("Saree review needs hero, side, back and complementary detail in order")
            if review["status"] == "approved" and not all(review.get("approval", {}).get(k) for k in ("recordedAt", "wording", "source")):
                raise RegisterError("Approval needs the actual user reply and time")
            assets = []
            for image in images:
                asset = self.asset(sku, image["localPath"])
                if asset["sha256"] != image.get("sha256"):
                    raise RegisterError("Reviewed image bytes changed")
                media_id = image.get("fileId", "")
                if review["status"] == "approved" and not media_id:
                    raise RegisterError("An approved durable gallery needs its actual Shopify media IDs")
                if media_id and not re.fullmatch(r"gid://shopify/MediaImage/[0-9]+", media_id):
                    raise RegisterError("Invalid Shopify media reference")
                assets.append({**asset, "view": image["view"], "mediaId": media_id})
            sources = [{**item, "sha256": sha} for item, sha in zip(source["sources"], previous["sourceHashes"])]
            for item in sources:
                self.file(sku, item)
            self.register.assert_fresh(snapshot, expected_row)
            return self.save(sku, {**source, "sources": sources, "sourceRevision": source_revision, "generated": assets,
                                  "cover": assets[0], "coverState": "current", "imageApproval": review["status"],
                                  "approval": review.get("approval")}, previous, "generated gallery reviewed", actor)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=["inspect", "sources", "generated", "existing-cover"])
    parser.add_argument("--root", default=operations_root())
    parser.add_argument("--sku", required=True)
    parser.add_argument("--expected-row-sha256")
    parser.add_argument("--expected-gallery-sha256")
    parser.add_argument("--actor", default="")
    parser.add_argument("--reason", default="")
    parser.add_argument("--append", action="store_true")
    parser.add_argument("--remove", action="append", default=[])
    parser.add_argument("--review", type=Path)
    parser.add_argument("--shopify-product", type=Path)
    parser.add_argument("--wording", default="")
    parser.add_argument("--prepare-staged", action="store_true", help="allow only source/cover preparation in the staged root")
    parser.add_argument("--files", nargs="*", type=Path, default=[])
    args = parser.parse_args()
    try:
        gallery = Gallery(args.root, preparation=args.prepare_staged)
        if args.action == "inspect":
            result = gallery.inspect(args.sku)
        elif args.action == "sources":
            result = gallery.sources(args.sku, args.expected_row_sha256, args.expected_gallery_sha256, args.files,
                                     actor=args.actor, reason=args.reason, append=args.append, remove=args.remove)
        elif args.action == "existing-cover":
            if len(args.files) != 1 or not args.shopify_product:
                raise RegisterError("Existing cover needs exactly one downloaded file and the actual Shopify product read")
            result = gallery.existing_cover(args.sku, args.expected_row_sha256, args.expected_gallery_sha256,
                                           json.loads(args.shopify_product.read_text()), args.files[0],
                                           actor=args.actor, wording=args.wording)
        else:
            result = gallery.generated(args.sku, args.expected_row_sha256, args.expected_gallery_sha256,
                                       json.loads(args.review.read_text()), actor=args.actor)
        print(json.dumps(result, indent=2))
    except (OSError, ValueError, RegisterError) as error:
        parser.exit(1, str(error) + "\n")


if __name__ == "__main__":
    main()
