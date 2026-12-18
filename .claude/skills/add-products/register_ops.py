#!/usr/bin/env python3
"""Logged, resumable operator transitions; never calls Shopify or changes stock/prices."""
import argparse
from contextlib import contextmanager
from datetime import datetime, timedelta, timezone
from decimal import Decimal, InvalidOperation
import fcntl
import hashlib
from html.parser import HTMLParser
import json
import os
from pathlib import Path
import re
import tempfile
from urllib.parse import urlsplit
import uuid
from zoneinfo import ZoneInfo

from read_register import DEFAULT_ROOT, STATUSES, read_register
from weights import shipping_weight
from operations_config import BUILD, ROOT_ID, SCHEMA_VERSION
from listing_material import listing_material

SKU = re.compile(r"PBS-(?:SAR|SKZ|MIN|RED|DUP|HOM|HFR|JEW)-[0-9]{3,}")
PATCH_KEYS = {"stage", "productId", "variantId", "inventoryItemId", "handle", "imageFileIds",
              "imageHashes", "inventoryIdempotencyKey", "inventoryInitialized", "lastError", "manualHold", "sourceGalleryRevision"}
STAGES = {"awaiting_photo", "photo_received", "images_prepared", "draft_created",
          "inventory_initialized", "media_attached", "ready", "published", "blocked"}
ROW_FIELDS = {"sku", "costPrice", "sellingPrice", "productStatus", "stockStatus", "shopifyUrl",
              "submittedAt", "publishedAt", "lastStockUpdateAt", "operatorNotes"}


class RegisterError(Exception):
    pass


def encoded(value):
    return (json.dumps(value, ensure_ascii=False, indent=2, allow_nan=False) + "\n").encode()


def digest(data):
    return hashlib.sha256(data).hexdigest()


def now():
    return datetime.now(ZoneInfo("Asia/Kolkata")).isoformat(timespec="seconds")


def verify_material_description(row, receipt):
    """Known client wording must appear in the fresh Shopify description read."""
    try:
        material, components = listing_material(row.get("sku", ""), row.get("material"))
    except ValueError as error:
        raise RegisterError(str(error)) from error
    if not material.strip() and not components:
        return
    description = receipt.get("descriptionHtml")
    if not isinstance(description, str):
        raise RegisterError("Read Shopify descriptionHtml to verify the supplied fabric/material")

    class DescriptionText(HTMLParser):
        def __init__(self):
            super().__init__(convert_charrefs=True)
            self.parts = []
            self.paragraphs = []
            self.paragraph = None

        def handle_starttag(self, tag, attrs):
            if tag == "p":
                self.paragraph = []

        def handle_endtag(self, tag):
            if tag == "p" and self.paragraph is not None:
                self.paragraphs.append(" ".join(self.paragraph))
                self.paragraph = None

        def handle_data(self, data):
            self.parts.append(data)
            if self.paragraph is not None:
                self.paragraph.append(data)

    parser = DescriptionText()
    parser.feed(description)
    normalize = lambda value: " ".join(value.split()).casefold()
    visible = normalize(" ".join(parser.parts))
    if material.strip() and normalize(material) not in visible:
        raise RegisterError("Shopify description does not contain the current supplied fabric/material")
    if components:
        for paragraph in parser.paragraphs:
            if normalize(paragraph).startswith("fabric / material:"):
                _, copied_components = listing_material(row["sku"], paragraph)
                if copied_components:
                    raise RegisterError("State the included pieces outside the Fabric / material line")


def initial_quantity(row):
    quantity = row.get("initialQuantity", 1)
    if type(quantity) is not int or not 1 <= quantity <= 2_147_483_647:
        raise RegisterError("Initial quantity must be a positive whole number within Shopify's integer range")
    return quantity


def money(value):
    try:
        if isinstance(value, bool):
            raise ValueError()
        result = Decimal(str(value))
        if not result.is_finite() or result < 0:
            raise ValueError()
        return result
    except (InvalidOperation, ValueError):
        raise RegisterError("Invalid price or cost")


def canonical_url(value):
    parsed = urlsplit(value)
    if (parsed.scheme != "https" or parsed.netloc not in {
            "periwinklebysherry.com", "periwinkle-by-sherry.myshopify.com"}
            or parsed.query or parsed.fragment
            or not re.fullmatch(r"/products/[a-z0-9]+(?:-[a-z0-9]+)*/?", parsed.path)):
        raise RegisterError("Use a canonical Periwinkle /products/<handle> HTTPS URL")
    return "https://periwinklebysherry.com" + parsed.path.rstrip("/")


class Register:
    def __init__(self, root, fault=None):
        self.root = Path(root).expanduser().resolve()
        self.fault = fault or (lambda phase: None)
        for directory in ["products", "log", "register/_replaced", *["register/" + s for s in STATUSES]]:
            if not self.path(directory).is_dir():
                raise RegisterError("Missing operations folder: " + directory)

    def path(self, relative):
        path = self.root / relative
        if not path.resolve().is_relative_to(self.root):
            raise RegisterError("Path escapes the operations folder")
        for parent in [path, *path.parents]:
            if parent == self.root:
                break
            if parent.is_symlink():
                raise RegisterError("Symlinks are not supported inside operational data")
        return path

    def json(self, relative):
        value = json.loads(self.path(relative).read_text())
        if not isinstance(value, dict):
            raise RegisterError("Expected a JSON object: " + relative)
        return value

    def key(self, sku):
        sku = sku.upper()
        if not SKU.fullmatch(sku) or int(sku.rsplit("-", 1)[1]) == 0:
            raise RegisterError("Invalid canonical SKU")
        return sku.lower()

    def atomic(self, relative, payload):
        destination = self.path(relative)
        destination.parent.mkdir(parents=True, exist_ok=True)
        staging = self.path("agent/tmp")
        staging.mkdir(parents=True, exist_ok=True)
        temporary = None
        try:
            with tempfile.NamedTemporaryFile(dir=staging, delete=False) as file:
                temporary = Path(file.name)
                file.write(payload)
                file.flush()
                os.fsync(file.fileno())
            os.replace(temporary, destination)
        finally:
            if temporary is not None and temporary.exists():
                temporary.unlink()

    def immutable(self, relative, payload):
        path = self.path(relative)
        if path.exists():
            if path.read_bytes() != payload:
                raise RegisterError("Existing transaction artifact differs: " + relative)
        else:
            self.atomic(relative, payload)

    @contextmanager
    def lock(self, *, staged_gallery_preparation=False):
        if self.path("settings.json").exists():
            settings = self.json("settings.json")
            if settings.get("schemaVersion", 0) >= SCHEMA_VERSION and (
                    settings.get("rootId") != ROOT_ID or settings.get("mode") not in
                    (("active", "staging") if staged_gallery_preparation else ("active",))):
                raise RegisterError("This operations root is staged/incompatible; complete cutover before writing")
        self.path("agent").mkdir(exist_ok=True)
        with self.path("agent/.lock").open("a") as file:
            try:
                fcntl.flock(file, fcntl.LOCK_EX | fcntl.LOCK_NB)
            except BlockingIOError:
                raise RegisterError("Another local operator helper is running")
            try:
                yield
            finally:
                fcntl.flock(file, fcntl.LOCK_UN)

    def pending(self, sku=None):
        transactions = [self.json(str(p.relative_to(self.root)))
                        for p in sorted(self.path("agent/transactions").glob("*.json"))]
        return [item for item in transactions if item.get("state") == "pending"
                and (sku is None or str(item.get("sku", "")).upper() == sku.upper())]

    def snapshot(self, sku):
        key = self.key(sku)
        for status in STATUSES:
            if any(re.match(re.escape(key) + r"(?:\D|$)", p.stem.lower()) and p.name != key + ".json"
                   for p in self.path("register/" + status).iterdir() if p.is_file()):
                raise RegisterError("Possible conflict copy for this SKU")
        candidates = [f"register/{status}/{key}.json" for status in STATUSES
                      if self.path(f"register/{status}/{key}.json").exists()]
        if len(candidates) != 1:
            raise RegisterError("Expected one current row; resolve missing/duplicate rows or recover its pending transaction")
        relative = candidates[0]
        raw = self.path(relative).read_bytes()
        row = self.json(relative)
        submission = self.json(f"products/{key}.json")
        if (not ROW_FIELDS.issubset(row) or not isinstance(row.get("sku"), str)
                or not isinstance(submission.get("sku"), str) or row["sku"].upper() != sku.upper()
                or row.get("productStatus") != relative.split("/")[1]
                or not row.get("submittedAt")
                or submission.get("submittedAt") != row["submittedAt"]
                or submission.get("sku", "").upper() != sku.upper()):
            raise RegisterError("SKU, submission identity or folder/status mismatch")
        job = None
        if self.path(f"agent/jobs/{key}.json").exists():
            candidate = self.json(f"agent/jobs/{key}.json")
            if candidate.get("submittedAt") == row["submittedAt"] and candidate.get("sku") == row["sku"]:
                job = candidate
        result = {"row": row, "sha256": digest(raw), "path": relative, "job": job,
                  "shippingWeight": shipping_weight(row)}
        gallery_path = self.path(f"galleries/{key}.json")
        if gallery_path.exists():
            gallery = self.json(f"galleries/{key}.json")
            if gallery.get("sku") != row["sku"] or gallery.get("submittedAt") != row["submittedAt"]:
                raise RegisterError("Gallery submission identity differs; reconcile before processing")
            result["gallery"] = {"sha256": digest(gallery_path.read_bytes()),
                                 "sourceRevision": gallery.get("sourceRevision", gallery.get("revision")),
                                 "state": gallery.get("state"), "verification": gallery.get("verification"),
                                 "imageApproval": gallery.get("imageApproval"), "cover": gallery.get("cover")}
        return result

    def queue(self):
        register = read_register(str(self.root))
        products, held_products, problems = [], [], list(register["problems"])
        for row in register["products"]:
            try:
                snapshot = self.snapshot(row["sku"])
                if snapshot["job"] and snapshot["job"].get("manualHold") is True:
                    held_products.append(snapshot)
                    continue
                if snapshot["job"] and snapshot["job"].get("stage") == "published" and row["status"] != "LIVE":
                    problems.append(f"{row['sku']}: previously published job was moved back; explicit rework is required")
                    continue
                if row["status"] == "NEW" or (snapshot["job"] and row["status"] in {"IN_PROGRESS", "READY_TO_PUBLISH"}):
                    products.append(snapshot)
            except (RegisterError, OSError, ValueError) as error:
                problems.append(f"{row.get('sku')}: {error}")
        products.sort(key=lambda item: (item["row"]["submittedAt"], item["row"]["sku"]))
        return {"products": products, "heldProducts": held_products, "pendingTransactions": self.pending(),
                "pendingStockRequests": register["pendingStockRequests"], "problems": problems}

    def assert_fresh(self, snapshot, expected):
        if snapshot["sha256"] != expected or digest(self.path(snapshot["path"]).read_bytes()) != expected:
            raise RegisterError("Register changed; reread it before continuing")

    def stock_ready(self, row):
        if row.get("stockStatus") != "IN_STOCK":
            raise RegisterError("An OUT_OF_STOCK row cannot be automatically processed")
        for path in self.path("stock-requests/PENDING").glob("*.json"):
            if path.name.startswith("_"):
                continue
            request = self.json(str(path.relative_to(self.root)))
            if (str(request.get("sku", "")).upper() == row["sku"].upper()
                    and request.get("requestedStockStatus") == "OUT_OF_STOCK"):
                raise RegisterError("Resolve the pending out-of-stock request before processing this SKU")

    def publication_receipt(self, row, job, receipt):
        self.stock_ready(row)
        if not isinstance(receipt, dict):
            raise RegisterError("Missing Shopify verification receipt")
        if "initialQuantity" in row and receipt.get("availableQuantity") != initial_quantity(row):
            raise RegisterError("Shopify available quantity does not match the recorded initial quantity")
        verify_material_description(row, receipt)
        # Recovery may temporarily have both old and new rows. Do not call
        # snapshot() here; verify the journal's row identity against the gallery.
        current = {"shippingWeight": shipping_weight(row)}
        gallery_path = self.path(f"galleries/{self.key(row['sku'])}.json")
        if gallery_path.exists():
            manifest = self.json(str(gallery_path.relative_to(self.root)))
            if manifest.get("sku") != row["sku"] or manifest.get("submittedAt") != row["submittedAt"]:
                raise RegisterError("Gallery submission identity differs")
            current["gallery"] = {**manifest, "sourceRevision": manifest.get("sourceRevision", manifest.get("revision"))}
            for asset in manifest.get("sources", []) + manifest.get("generated", []):
                path = asset.get("path", "")
                if (not isinstance(path, str) or not path.startswith(f"gallery-assets/{self.key(row['sku'])}/")
                        or any(part in (".", "..") for part in path.split("/"))
                        or not self.path(path).is_file() or not asset.get("sha256")
                        or digest(self.path(path).read_bytes()) != asset["sha256"]):
                    raise RegisterError("Gallery asset bytes need verification before publication")
        if "gallery" in current:
            gallery = current["gallery"]
            cover = gallery.get("cover") or {}
            if (gallery.get("state") != "complete" or gallery.get("verification") not in {"confirmed", "client_confirmed"}
                    or not gallery.get("sources") or len(gallery["sources"]) != gallery.get("expectedCount")
                    or len(gallery["sources"]) != gallery.get("savedCount")
                    or gallery.get("imageApproval") != "approved"
                    or gallery.get("approval", {}).get("scope") == "existing_shopify_cover"
                    or job.get("sourceGalleryRevision") != gallery.get("sourceRevision")
                    or not cover.get("mediaId") or receipt.get("featuredMediaId") != cover["mediaId"]):
                raise RegisterError("Current Drive gallery needs approval and verified Shopify featured media")
        weight = current["shippingWeight"]
        if row["sku"].split("-")[1] in {"HOM", "HFR"} and weight["weightGrams"] is None:
            raise RegisterError("An individual Home Decor/Home Furnishing weight is required before publication")
        if row.get("weightGrams") not in (None, ""):
            if (receipt.get("weightUnit") != "GRAMS"
                    or money(receipt.get("weightGrams", "0")) != Decimal(str(weight["weightGrams"]))):
                raise RegisterError("Shopify weight does not match the current per-item register value")
        if not isinstance(receipt, dict):
            raise RegisterError("Missing Shopify verification receipt")
        try:
            checked = datetime.fromisoformat(receipt["checkedAt"])
            age = datetime.now(timezone.utc) - checked.astimezone(timezone.utc)
            if checked.tzinfo is None or not timedelta(seconds=-60) <= age <= timedelta(minutes=10):
                raise ValueError()
            if (receipt["sku"] != row["sku"] or receipt["productId"] != job.get("productId")
                    or canonical_url(receipt["url"]) != row["shopifyUrl"]
                    or receipt["status"] != "ACTIVE" or receipt["onlineStorePublished"] is not True
                    or money(receipt["price"]) != money(row["sellingPrice"])
                    or money(receipt["cost"]) != money(row["costPrice"])
                    or type(receipt["mediaCount"]) is not int or receipt["mediaCount"] < 2
                    or receipt["inventoryPolicy"] != "DENY" or receipt["taxable"] is not False
                    or receipt["vendor"] != "Periwinkle By Sherry"
                    or any(receipt[key] is not True for key in ["singleDefaultVariant", "tracked",
                           "requiresShipping", "categorySet", "collectionsVerified", "contentVerified"])):
                raise ValueError()
        except (KeyError, TypeError, ValueError, RegisterError):
            raise RegisterError("Fresh Shopify publication/listing verification is incomplete or mismatches the row")

    def hold_receipt(self, row, job, receipt):
        try:
            checked = datetime.fromisoformat(receipt["checkedAt"])
            age = datetime.now(timezone.utc) - checked.astimezone(timezone.utc)
            if (checked.tzinfo is None or not timedelta(seconds=-60) <= age <= timedelta(minutes=10)
                    or receipt["sku"] != row["sku"] or receipt["productId"] != job.get("productId")
                    or canonical_url(receipt["url"]) != row["shopifyUrl"]
                    or receipt["status"] != "DRAFT" or receipt["onlineStorePublished"] is not False
                    or money(receipt["price"]) != money(row["sellingPrice"])
                    or money(receipt["cost"]) != money(row["costPrice"])
                    or not isinstance(receipt["reason"], str) or not receipt["reason"].strip()
                    or len(receipt["reason"]) > 4000):
                raise ValueError()
        except (KeyError, TypeError, ValueError, RegisterError):
            raise RegisterError("Fresh Shopify draft-hold verification is incomplete or mismatches the row")

    def transition(self, action, sku, expected, url=None, receipt=None, *, material=None):
        if self.path("settings.json").exists() and self.json("settings.json").get("fixtureKey"):
            raise RegisterError("Phone test records cannot enter the agent listing workflow")
        with self.lock():
            if self.pending(sku):
                raise RegisterError("Recover the pending transaction for this SKU first")
            snapshot = self.snapshot(sku)
            row, job = snapshot["row"], snapshot["job"]
            status = row["productStatus"]
            if job and ((action == "start" and status == "IN_PROGRESS")
                        or (action == "ready" and status == "READY_TO_PUBLISH" and row["shopifyUrl"] == canonical_url(url))
                        or (action == "publish" and status == "LIVE")
                        or (action == "hold" and status == "IN_PROGRESS" and job.get("manualHold") is True)):
                return {"changed": False, "row": row}
            self.assert_fresh(snapshot, expected)
            if action != "correct-material" and job and job.get("manualHold") is True:
                raise RegisterError("Explicitly release the manual hold before continuing this product")
            if action not in {"hold", "correct-material"} and money(row["sellingPrice"]) <= money(row["costPrice"]):
                raise RegisterError("Selling price must be above cost before automatic processing")
            timestamp, transaction_id = now(), str(uuid.uuid4())
            after = dict(row)
            if action == "correct-material" and status == "IN_PROGRESS" and job:
                if not isinstance(material, str) or not material.strip() or len(material) > 4000:
                    raise RegisterError("Provide a nonempty material correction of at most 4000 characters")
                previous = row.get("material", "")
                if previous == material:
                    return {"changed": False, "row": row}
                after["material"] = material
                event_type, new = "MATERIAL_CORRECTED", material
            elif action == "start" and status == "NEW":
                if job:
                    raise RegisterError("This submission was already claimed and moved back; explicit rework is required")
                self.stock_ready(row)
                initial_quantity(row)
                after["productStatus"] = "IN_PROGRESS"
                job = {"version": 1, "sku": row["sku"], "submittedAt": row["submittedAt"],
                       "startedAt": timestamp, "stage": "awaiting_photo"}
                if "gallery" in snapshot:
                    if (snapshot["gallery"].get("state") != "complete"
                            or snapshot["gallery"].get("verification") not in {"confirmed", "client_confirmed"}):
                        raise RegisterError("Complete the interrupted source gallery before starting")
                    job["sourceGalleryRevision"] = snapshot["gallery"]["sourceRevision"]
                event_type, previous, new = "PROCESSING_STARTED", "NEW", "IN_PROGRESS"
            elif action == "hold" and status == "LIVE" and job:
                self.hold_receipt(row, job, receipt)
                after["productStatus"] = "IN_PROGRESS"
                job = {**job, "stage": "blocked", "manualHold": True,
                       "lastError": receipt["reason"], "holdReceipt": receipt, "updatedAt": timestamp}
                event_type, previous, new = "STATUS_MOVED_BACK", "LIVE", "IN_PROGRESS"
            elif action == "ready" and status in {"IN_PROGRESS", "READY_TO_PUBLISH"} and job:
                if not re.fullmatch(r"gid://shopify/Product/[0-9]+", job.get("productId", "")):
                    raise RegisterError("Checkpoint the verified Shopify product ID first")
                verified_url = canonical_url(url)
                if not job.get("handle") or urlsplit(verified_url).path != "/products/" + job["handle"]:
                    raise RegisterError("URL must match the verified handle in the job checkpoint")
                after.update(productStatus="READY_TO_PUBLISH", shopifyUrl=verified_url)
                event_type, previous, new = "SHOPIFY_URL_RECORDED", row["shopifyUrl"], after["shopifyUrl"]
                job = {**job, "stage": "ready"}
            elif action == "publish" and status == "READY_TO_PUBLISH" and job:
                self.publication_receipt(row, job, receipt)
                after.update(productStatus="LIVE", publishedAt=row["publishedAt"] or timestamp)
                event_type, previous, new = "PRODUCT_PUBLISHED", status, "LIVE"
                job = {**job, "stage": "published", "publicationReceipt": receipt}
            else:
                raise RegisterError("Unsupported transition or product not owned by this agent workflow")
            event = {"timestamp": timestamp, "sku": row["sku"], "eventType": event_type,
                     "previousValue": previous, "newValue": new, "source": "operator",
                     "writerBuild": BUILD,
                     "notes": "Agent /add-products; transaction " + transaction_id
                              + ("; " + receipt["reason"] if action == "hold" else "")}
            before_bytes = self.path(snapshot["path"]).read_bytes()
            if digest(before_bytes) != expected:
                raise RegisterError("Register changed before transaction preparation")
            intent = {"version": 1, "id": transaction_id, "state": "pending", "action": action,
                      "sku": row["sku"], "beforeText": before_bytes.decode(),
                      "beforeSha256": expected, "before": row, "after": after, "jobAfter": job, "event": event}
            self.immutable(f"agent/transactions/{transaction_id}.json", encoded(intent))
            self.fault("intent")
            return self.finish(intent, receipt)

    def finish(self, intent, receipt=None):
        # Derive every path; never execute path strings from a journal file.
        transaction_id = str(uuid.UUID(intent["id"]))
        key = self.key(intent["sku"])
        before, after = intent["before"], intent["after"]
        material_correction = intent["action"] == "correct-material"
        allowed_changes = {"material"} if material_correction else {"productStatus", "shopifyUrl", "publishedAt"}
        transitions = {"start": {("NEW", "IN_PROGRESS", "PROCESSING_STARTED")},
                       "ready": {("IN_PROGRESS", "READY_TO_PUBLISH", "SHOPIFY_URL_RECORDED"),
                                 ("READY_TO_PUBLISH", "READY_TO_PUBLISH", "SHOPIFY_URL_RECORDED")},
                       "publish": {("READY_TO_PUBLISH", "LIVE", "PRODUCT_PUBLISHED")},
                       "hold": {("LIVE", "IN_PROGRESS", "STATUS_MOVED_BACK")},
                       "correct-material": {("IN_PROGRESS", "IN_PROGRESS", "MATERIAL_CORRECTED")}}
        allowed = transitions.get(intent["action"], set())
        optional_keys = {"material"} if material_correction else set()
        if ((set(before) - optional_keys) != (set(after) - optional_keys)
                or any(before[k] != after[k] for k in before if k not in allowed_changes)
                or (before["productStatus"], after["productStatus"], intent["event"]["eventType"]) not in allowed
                or before["sku"] != intent["sku"] or intent["jobAfter"]["submittedAt"] != before["submittedAt"]
                or intent["jobAfter"].get("sku") != before["sku"] or intent["event"].get("sku") != before["sku"]
                or digest(intent["beforeText"].encode()) != intent["beforeSha256"]
                or json.loads(intent["beforeText"]) != before):
            raise RegisterError("Invalid transaction intent")
        if material_correction and (not isinstance(after.get("material"), str) or not after["material"].strip()
                                    or len(after["material"]) > 4000
                                    or intent["event"].get("previousValue") != before.get("material", "")
                                    or intent["event"].get("newValue") != after["material"]):
            raise RegisterError("Material correction must match the event and current row")
        if intent["action"] == "hold":
            if (after["shopifyUrl"] != before["shopifyUrl"] or after["publishedAt"] != before["publishedAt"]
                    or intent["jobAfter"].get("manualHold") is not True):
                raise RegisterError("A draft hold must preserve the original link and publication time")
            self.hold_receipt(before, intent["jobAfter"], receipt)
            intent["jobAfter"]["holdReceipt"] = receipt
        if intent["action"] == "publish":
            self.publication_receipt(before, intent["jobAfter"], receipt)
            intent["jobAfter"]["publicationReceipt"] = receipt
        source = f"register/{before['productStatus']}/{key}.json"
        target = f"register/{after['productStatus']}/{key}.json"
        old, new = intent["beforeText"].encode(), encoded(after)
        for status in STATUSES:
            relative = f"register/{status}/{key}.json"
            if self.path(relative).exists():
                content = self.path(relative).read_bytes()
                if not ((relative == source and content == old) or (relative == target and content == new)):
                    raise RegisterError("Current row differs from the transaction; no automatic overwrite")
        if not self.path(source).exists() and not self.path(target).exists():
            raise RegisterError("Transaction row was removed")
        self.immutable(f"register/_replaced/agent-{transaction_id}/{key}.json", old)
        self.fault("archive")
        if source == target:
            if self.path(target).read_bytes() == old:
                self.atomic(target, new)
        else:
            self.immutable(target, new)
        self.fault("row")
        self.immutable(f"log/agent-{transaction_id}-{key}.json", encoded(intent["event"]))
        self.fault("log")
        if source != target and self.path(source).exists():
            if self.path(source).read_bytes() != old:
                raise RegisterError("Source changed before archiving completed")
            self.path(source).unlink()  # An exact copy was verified in _replaced first.
        self.fault("source_removed")
        self.atomic(f"agent/jobs/{key}.json", encoded(intent["jobAfter"]))
        self.atomic(f"agent/transactions/{transaction_id}.json", encoded({**intent, "state": "complete"}))
        return {"changed": True, "row": after, "transactionId": transaction_id}

    def recover(self, transaction_id, receipt=None):
        with self.lock():
            transaction_id = str(uuid.UUID(transaction_id))
            intent = self.json(f"agent/transactions/{transaction_id}.json")
            if intent["state"] == "complete":
                return {"changed": False, "row": intent["after"]}
            return self.finish(intent, receipt)

    def retire_duplicate(self, sku, expected, duplicate_of):
        """Reserve the SKU and archive its unpublished submission and current metadata."""
        sku, duplicate_of = sku.upper(), duplicate_of.upper()
        key = self.key(sku)
        if sku == duplicate_of or sku.split("-")[1] != duplicate_of.split("-")[1]:
            raise RegisterError("Specify a different SKU in the same category")
        marker_path = f"products/_retired/{key}.json"
        with self.lock():
            marker_file = self.path(marker_path)
            if marker_file.exists():
                marker = self.json(marker_path)
                if (marker["sku"], marker["duplicateOf"], marker["rowSha256"]) != (sku, duplicate_of, expected):
                    raise RegisterError("The retirement record belongs to a different operation")
                if marker["state"] == "retired":
                    return marker
            else:
                snapshot = self.snapshot(sku)
                self.assert_fresh(snapshot, expected)
                row, job = snapshot["row"], snapshot["job"] or {}
                target = self.snapshot(duplicate_of)
                if (self.pending(sku) or row["productStatus"] != "IN_PROGRESS" or row["shopifyUrl"]
                        or job.get("stage") != "blocked" or job.get("productId")
                        or target["row"]["productStatus"] != "LIVE"):
                    raise RegisterError("Retirement requires an unpublished blocked duplicate and a live target")
                self.stock_ready(row)
                archive_id = str(uuid.uuid4())
                paths = self.duplicate_archive_paths(key, archive_id)
                hashes = {source: digest(self.path(source).read_bytes()) for source in paths}
                if hashes[snapshot["path"]] != expected:
                    raise RegisterError("The duplicate row changed before retirement")
                marker = {"sku": sku, "duplicateOf": duplicate_of, "rowSha256": expected,
                          "archiveId": archive_id, "timestamp": now(), "state": "archiving",
                          "sourceHashes": hashes}
                self.immutable(marker_path, encoded(marker))
            archive_id = str(uuid.UUID(marker["archiveId"]))
            paths = self.duplicate_archive_paths(key, archive_id)
            for source, archive in paths.items():
                original = self.path(source)
                payload = (original if original.exists() else self.path(archive)).read_bytes()
                if digest(payload) != marker["sourceHashes"][source]:
                    raise RegisterError("Retirement data changed: " + source)
                self.immutable(archive, payload)
            event = {"timestamp": marker["timestamp"], "sku": sku, "eventType": "SUBMISSION_CANCELLED",
                     "previousValue": "IN_PROGRESS", "newValue": "CANCELLED", "source": "operator",
                     "notes": "Client confirmed a second unit of " + duplicate_of + "; SKU retired",
                     "writerBuild": BUILD}
            self.immutable(f"log/agent-{archive_id}-{key}.json", encoded(event))
            for source in paths:
                original = self.path(source)
                if original.exists():
                    if digest(original.read_bytes()) != marker["sourceHashes"][source]:
                        raise RegisterError("Retirement data changed before removal: " + source)
                    original.unlink()
            marker["state"] = "retired"
            self.atomic(marker_path, encoded(marker))
            return marker

    def duplicate_archive_paths(self, key, archive_id):
        return {
            f"register/IN_PROGRESS/{key}.json": f"register/_cancelled/{archive_id}/{key}.json",
            f"products/{key}.json": f"products/_cancelled/{archive_id}/{key}.json",
            f"galleries/{key}.json": f"gallery-history/{key}/{archive_id}-retired.json",
            f"agent/jobs/{key}.json": f"agent/jobs/_cancelled/{archive_id}/{key}.json",
        }

    def checkpoint(self, sku, expected, patch):
        if not isinstance(patch, dict) or set(patch) - PATCH_KEYS or len(encoded(patch)) > 65536:
            raise RegisterError("Checkpoint accepts only processing metadata, never register fields or image bytes")
        if "stage" in patch and patch["stage"] not in STAGES:
            raise RegisterError("Unknown checkpoint stage")
        for key, kind in [("productId", "Product"), ("variantId", "ProductVariant"), ("inventoryItemId", "InventoryItem")]:
            if key in patch and (not isinstance(patch[key], str) or not re.fullmatch(r"gid://shopify/" + kind + r"/[0-9]+", patch[key])):
                raise RegisterError("Invalid Shopify identifier")
        if "imageFileIds" in patch and (not isinstance(patch["imageFileIds"], list) or any(
                not isinstance(value, str) or not re.fullmatch(r"gid://shopify/(?:MediaImage|GenericFile|Video|Model3d)/[0-9]+", value)
                for value in patch["imageFileIds"])):
            raise RegisterError("Image files must be Shopify IDs, not image data")
        for flag in ["inventoryInitialized", "manualHold"]:
            if flag in patch and not isinstance(patch[flag], bool):
                raise RegisterError(flag + " must be a boolean")
        if "inventoryIdempotencyKey" in patch:
            uuid.UUID(patch["inventoryIdempotencyKey"])
        if "handle" in patch and (not isinstance(patch["handle"], str) or not re.fullmatch(r"[a-z0-9]+(?:-[a-z0-9]+)*", patch["handle"])):
            raise RegisterError("Invalid product handle")
        if "lastError" in patch and (not isinstance(patch["lastError"], str) or len(patch["lastError"]) > 4000):
            raise RegisterError("lastError must be a short text message")
        if "imageHashes" in patch and (not isinstance(patch["imageHashes"], list) or
                any(not isinstance(h, str) or not re.fullmatch(r"[a-f0-9]{64}", h) for h in patch["imageHashes"])):
            raise RegisterError("Image hashes must be SHA-256 values, not image data")
        if "sourceGalleryRevision" in patch and (not isinstance(patch["sourceGalleryRevision"], str)
                or not re.fullmatch(r"[a-zA-Z0-9_-]{1,128}", patch["sourceGalleryRevision"])):
            raise RegisterError("Invalid source gallery revision")
        with self.lock():
            if self.pending(sku):
                raise RegisterError("Recover the pending transaction first")
            snapshot = self.snapshot(sku)
            self.assert_fresh(snapshot, expected)
            if not snapshot["job"]:
                raise RegisterError("Start this product through the agent helper first")
            if "sourceGalleryRevision" in patch and patch["sourceGalleryRevision"] != snapshot.get("gallery", {}).get("sourceRevision"):
                raise RegisterError("Source revision does not match the current gallery")
            if ("productId" in patch and snapshot["job"].get("productId")
                    and snapshot["job"]["productId"] != patch["productId"]):
                raise RegisterError("Shopify product identity cannot change on retry")
            job = {**snapshot["job"], **patch, "updatedAt": now()}
            self.atomic(f"agent/jobs/{self.key(sku)}.json", encoded(job))
            return job


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", default=DEFAULT_ROOT)
    parser.add_argument("action", choices=["queue", "snapshot", "start", "ready", "publish", "hold", "checkpoint", "recover", "retire-duplicate", "correct-material"])
    parser.add_argument("--sku")
    parser.add_argument("--expected-sha256")
    parser.add_argument("--url")
    parser.add_argument("--receipt", type=Path)
    parser.add_argument("--patch", type=Path)
    parser.add_argument("--transaction-id")
    parser.add_argument("--duplicate-of")
    parser.add_argument("--material")
    args = parser.parse_args()
    try:
        register = Register(args.root)
        receipt = json.loads(args.receipt.read_text()) if args.receipt else None
        if args.action == "queue":
            result = register.queue()
        elif args.action == "recover":
            result = register.recover(args.transaction_id, receipt)
        elif not args.sku:
            parser.error("--sku is required")
        elif args.action == "snapshot":
            result = register.snapshot(args.sku)
        elif args.action == "checkpoint":
            result = register.checkpoint(args.sku, args.expected_sha256, json.loads(args.patch.read_text()))
        elif args.action == "retire-duplicate":
            if not args.duplicate_of:
                parser.error("--duplicate-of is required")
            result = register.retire_duplicate(args.sku, args.expected_sha256, args.duplicate_of)
        else:
            result = register.transition(args.action, args.sku, args.expected_sha256, args.url, receipt, material=args.material)
        print(json.dumps(result, indent=2, ensure_ascii=False))
    except (RegisterError, OSError, ValueError, TypeError, KeyError) as error:
        parser.exit(1, f"{error}\n")


if __name__ == "__main__":
    main()
