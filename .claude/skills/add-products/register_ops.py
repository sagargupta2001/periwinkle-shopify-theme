#!/usr/bin/env python3
"""Logged, resumable Register changes: listing steps, corrections and stock requests. Never calls Shopify."""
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
import sys
import tempfile
from urllib.parse import urlsplit
import uuid
from zoneinfo import ZoneInfo

from read_register import DEFAULT_ROOT, STATUSES, read_register
from weights import parse_weight, shipping_weight
from operations_config import CATEGORIES, COLOUR_RULE, GROUP_RULE, OPERATOR_BUILD, ROOT_ID, SCHEMA_VERSION
from listing_material import listing_material

SKU = re.compile(r"PBS-(?:" + "|".join(code for _, code in CATEGORIES) + r")-[0-9]{3,}")
PATCH_KEYS = {"stage", "productId", "variantId", "inventoryItemId", "handle", "imageFileIds",
              "imageHashes", "inventoryIdempotencyKey", "inventoryInitialized", "lastError", "manualHold", "sourceGalleryRevision"}
STAGES = {"awaiting_photo", "photo_received", "images_prepared", "draft_created",
          "inventory_initialized", "media_attached", "ready", "published", "blocked"}
ROW_FIELDS = {"sku", "costPrice", "sellingPrice", "productStatus", "stockStatus", "shopifyUrl",
              "submittedAt", "publishedAt", "lastStockUpdateAt", "operatorNotes"}

# Same-status changes to a current row: the fields each may change, and its event.
CORRECTIONS = {"correct-price": ({"costPrice", "sellingPrice"}, "PRICE_CORRECTED"),
               "correct-weight": ({"weightGrams", "weightBasis", "weightSource"}, "WEIGHT_CORRECTED"),
               "correct-material": ({"material"}, "MATERIAL_CORRECTED"),
               "correct-colour": ({"colour"}, "COLOUR_CORRECTED"),
               "group-colours": ({"colourGroup"}, "COLOUR_GROUP_CORRECTED"),
               "complete-stock": ({"stockStatus", "lastStockUpdateAt"}, "STOCK_REQUEST_COMPLETED")}
# Clothing shows Shopify's Fabric values as labels on its product page (decision 51).
FABRIC_LABEL_CATEGORIES = {"SAR", "SKZ", "DUP", "RED"}
LOOKUP_PATH = "views/lookup.json"
RECORD_NAME = re.compile(r"pbs-[a-z]{3}-[0-9]{3,}\.json")
REQUEST_ID = re.compile(r"[0-9]{14}-(pbs-[a-z]{3}-[0-9]{3,})")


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


def verify_fabric_labels(row, receipt):
    """New clothing needs the fabric names that Shopify will show on its page."""
    if row["sku"].split("-")[1] not in FABRIC_LABEL_CATEGORIES or row.get("publishedAt"):
        return  # A product returning to sale keeps the label state it was first published with.
    labels = receipt.get("fabricLabels")
    if not isinstance(labels, list) or not labels:
        raise RegisterError("Clothing needs a fabric label: set Shopify's Fabric field (shopify.fabric) from the "
                            "client's wording, then read its names back as fabricLabels. Ask if the fabric is unknown")
    if any(not isinstance(label, str) or not label.strip() or "#" in label for label in labels):
        raise RegisterError("Fabric labels must be clean names that customers can read, such as Chanderi Silk")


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


def rupees(value):
    """A price as the shortcuts store it: a plain JSON number with at most two decimals."""
    amount = money(value)
    if amount != amount.quantize(Decimal("0.01")):
        raise RegisterError("Prices have at most two decimal places")
    return int(amount) if amount == int(amount) else float(amount)


def recently_checked(receipt):
    checked = datetime.fromisoformat(receipt["checkedAt"])
    age = datetime.now(timezone.utc) - checked.astimezone(timezone.utc)
    return checked.tzinfo is not None and timedelta(seconds=-60) <= age <= timedelta(minutes=10)


def canonical_url(value):
    parsed = urlsplit(value)
    if (parsed.scheme != "https" or parsed.netloc not in {
            "periwinklebysherry.com", "periwinkle-by-sherry.myshopify.com"}
            or parsed.query or parsed.fragment
            or not re.fullmatch(r"/products/[a-z0-9]+(?:-[a-z0-9]+)*/?", parsed.path)):
        raise RegisterError("Use a canonical Periwinkle /products/<handle> HTTPS URL")
    return "https://periwinklebysherry.com" + parsed.path.rstrip("/")


def valid_colour(value):
    return isinstance(value, str) and value == value.strip() and re.fullmatch(COLOUR_RULE, value) is not None


def same_colour(first, second):
    return " ".join(first.split()).casefold() == " ".join(second.split()).casefold()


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
        settings = {}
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
                try:
                    if settings.get("mode") != "staging":  # A staged copy must match its receipt.
                        self.refresh_lookup()
                except (OSError, RegisterError) as error:
                    # The change itself is saved. The phone falls back to listing the folders.
                    print(f"Lookup list not refreshed: {error}", file=sys.stderr)
                fcntl.flock(file, fcntl.LOCK_UN)

    def refresh_lookup(self):
        """Rewrite the Operator's list of LIVE products from the real folders, if it changed.

        A phone needs about 10 ms per file to list a folder. Only this helper moves
        products into or out of LIVE, and every such move holds the lock, so rebuilding
        here keeps the list right. It holds names only; the phone still reads each record.
        """
        if not self.path("views").is_dir() or not self.path("galleries").is_dir():
            return False
        def keys(folder):
            return sorted(p.stem for p in self.path(folder).iterdir() if RECORD_NAME.fullmatch(p.name))
        live = keys("register/LIVE")
        photos = sorted(set(keys("galleries")) - set(live))
        payload = encoded({"version": 1, "live": "\n".join(live), "photos": "\n".join(photos)})
        path = self.path(LOOKUP_PATH)
        if path.exists() and path.read_bytes() == payload:
            return False
        self.atomic(LOOKUP_PATH, payload)
        return True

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
        if "colour" in row or "colourGroup" in row:
            if not valid_colour(row.get("colour")) or not re.fullmatch(GROUP_RULE, str(row.get("colourGroup", ""))):
                raise RegisterError("This record's colour or colour group is damaged")
            result["otherColours"] = self.other_colours(row)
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

    def other_colours(self, row):
        """The other SKUs of this item, each with its own status and Shopify IDs."""
        category, found = row["sku"].split("-")[1].lower(), {}
        for status in STATUSES:  # The furthest status wins, as everywhere else.
            for path in self.path("register/" + status).glob(f"pbs-{category}-*.json"):
                other = self.json(str(path.relative_to(self.root)))
                if (RECORD_NAME.fullmatch(path.name) and other.get("colourGroup") == row["colourGroup"]
                        and other.get("sku") != row["sku"]):
                    found[other["sku"]] = {"sku": other["sku"], "colour": other.get("colour", ""), "status": status,
                                           "submittedAt": other.get("submittedAt")}
        for sku, other in found.items():
            job_path = f"agent/jobs/{sku.lower()}.json"
            job = self.json(job_path) if self.path(job_path).exists() else {}
            if job.get("submittedAt") != other.pop("submittedAt"):
                job = {}
            other.update(productId=job.get("productId"), variantId=job.get("variantId"), handle=job.get("handle"))
        return [found[sku] for sku in sorted(found)]

    def colour_receipt(self, row, job, receipt):
        """Check one colour of a listing: its own option value and photo, and that no other colour was lost."""
        others = {other["sku"]: other for other in self.other_colours(row) if other["productId"] == job.get("productId")}
        variants = receipt.get("variants")
        if (not isinstance(variants, list) or not variants
                or any(not isinstance(v, dict) or not isinstance(v.get("sku"), str) or not isinstance(v.get("colour"), str) for v in variants)):
            raise RegisterError("Read every variant's id, sku and colour from Shopify for an item sold by colour")
        by_sku = {v["sku"]: v for v in variants}
        if len(by_sku) != len(variants) or set(by_sku) != {row["sku"], *others}:
            raise RegisterError("Shopify variants do not match the colours recorded for this item: "
                                + ", ".join(sorted({row["sku"], *others} ^ set(by_sku))))
        if not job.get("variantId") or by_sku[row["sku"]].get("variantId") != job["variantId"]:
            raise RegisterError("Checkpoint this colour's own Shopify variant ID first")
        if any(by_sku[sku].get("variantId") != other["variantId"] for sku, other in others.items()):
            raise RegisterError("Another colour's Shopify variant ID differs from its record")
        if len(variants) == 1:  # One colour so far: an ordinary product without a picker.
            if receipt.get("singleDefaultVariant") is not True:
                raise RegisterError("An item in one colour uses the single default variant")
            return
        if receipt.get("singleDefaultVariant") is not False or receipt.get("optionNames") != ["Colour"]:
            raise RegisterError("An item in several colours needs exactly one option, named Colour")
        if any(not same_colour(by_sku[sku]["colour"], colour) for sku, colour in
               [(row["sku"], row["colour"]), *((sku, other["colour"]) for sku, other in others.items())]):
            raise RegisterError("A Shopify colour differs from the Register")
        if type(receipt.get("mediaCount")) is not int or receipt["mediaCount"] < 2 * len(variants):
            raise RegisterError("Each colour needs its own hero and supporting image")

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
                for other in snapshot.get("otherColours", []):
                    if row["sku"] < other["sku"] and same_colour(row["colour"], other["colour"]):
                        problems.append(f"{row['sku']} and {other['sku']} are the same item in the same colour ({row['colour']}); ask the client")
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
        verify_fabric_labels(row, receipt)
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
        coloured = "colourGroup" in row
        if coloured:
            self.colour_receipt(row, job, receipt)
        # With several colours, the first one is featured and each colour shows its own hero.
        hero = "variantMediaId" if coloured and len(receipt["variants"]) > 1 else "featuredMediaId"
        if hero == "variantMediaId" and not (receipt.get("featuredMediaId") and receipt.get("variantMediaId")):
            raise RegisterError("Read the product's featured media and this colour's own media")
        if "gallery" in current:
            gallery = current["gallery"]
            cover = gallery.get("cover") or {}
            if (gallery.get("state") != "complete" or gallery.get("verification") not in {"confirmed", "client_confirmed"}
                    or not gallery.get("sources") or len(gallery["sources"]) != gallery.get("expectedCount")
                    or len(gallery["sources"]) != gallery.get("savedCount")
                    or gallery.get("imageApproval") != "approved"
                    or gallery.get("approval", {}).get("scope") == "existing_shopify_cover"
                    or job.get("sourceGalleryRevision") != gallery.get("sourceRevision")
                    or not cover.get("mediaId") or receipt.get(hero) != cover["mediaId"]):
                raise RegisterError("Current Drive gallery needs approval and verified Shopify featured media")
        weight = current["shippingWeight"]
        if row["sku"].split("-")[1] in {"HOM", "HFR", "ACC"} and weight["weightGrams"] is None:
            raise RegisterError("An individual Home Decor/Home Furnishing/Accessory weight is required before publication")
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
                    or any(receipt[key] is not True for key in [*([] if coloured else ["singleDefaultVariant"]), "tracked",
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

    def transition(self, action, sku, expected, url=None, receipt=None, *, reason=None):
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
                        or (action == "move-back" and status == "IN_PROGRESS")
                        or (action == "hold" and status == "IN_PROGRESS" and job.get("manualHold") is True)):
                return {"changed": False, "row": row}
            self.assert_fresh(snapshot, expected)
            if job and job.get("manualHold") is True:
                raise RegisterError("Explicitly release the manual hold before continuing this product")
            if action not in {"hold", "move-back"} and money(row["sellingPrice"]) <= money(row["costPrice"]):
                raise RegisterError("Selling price must be above cost before automatic processing")
            timestamp, transaction_id = now(), str(uuid.uuid4())
            after = dict(row)
            if action == "start" and status == "NEW":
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
            elif action == "move-back" and status == "READY_TO_PUBLISH" and job:
                if not isinstance(reason, str) or not reason.strip() or len(reason) > 4000:
                    raise RegisterError("Give a short reason for moving this product back")
                after["productStatus"] = "IN_PROGRESS"
                job = {**job, "stage": "media_attached", "updatedAt": timestamp}
                event_type, previous, new = "STATUS_MOVED_BACK", status, "IN_PROGRESS"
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
            note = receipt["reason"] if action == "hold" else reason if action == "move-back" else ""
            event = self.event(timestamp, row["sku"], event_type, previous, new, transaction_id, note)
            result = self.commit(action, snapshot, expected, after, job, event, transaction_id, receipt)
            if action == "hold" and "otherColours" in snapshot:
                # A draft hides the whole page, so these colours need their own hold too.
                result["otherColoursStillLive"] = [o["sku"] for o in snapshot["otherColours"]
                                                   if o["status"] == "LIVE" and o["productId"] == job["productId"]]
            return result

    def event(self, timestamp, sku, event_type, previous, new, transaction_id, note=""):
        return {"timestamp": timestamp, "sku": sku, "eventType": event_type, "previousValue": previous, "newValue": new,
                "source": "operator", "writerBuild": OPERATOR_BUILD,
                "notes": "Agent /add-products; transaction " + transaction_id + ("; " + note if note else "")}

    def commit(self, action, snapshot, expected, after, job, event, transaction_id, receipt=None, **details):
        """Persist the intent, then apply it. Called with the lock held."""
        before_bytes = self.path(snapshot["path"]).read_bytes()
        if digest(before_bytes) != expected:
            raise RegisterError("Register changed before transaction preparation")
        intent = {"version": 1, "id": transaction_id, "state": "pending", "action": action,
                  "sku": snapshot["row"]["sku"], "beforeText": before_bytes.decode(),
                  "beforeSha256": expected, "before": snapshot["row"], "after": after, "jobAfter": job, "event": event, **details}
        self.immutable(f"agent/transactions/{transaction_id}.json", encoded(intent))
        self.fault("intent")
        return self.finish(intent, receipt)

    def correct(self, action, sku, expected, values, *, reason=""):
        """Correct prices, item weight, material or colour at any status, listed or not.

        The Register is corrected first; the result says whether Shopify now differs.
        """
        if action not in {"correct-price", "correct-weight", "correct-material", "correct-colour", "group-colours"} or set(values) != CORRECTIONS[action][0]:
            raise RegisterError("Unsupported correction")
        self.refuse_fixture()
        with self.lock():
            if self.pending(sku):
                raise RegisterError("Recover the pending transaction for this SKU first")
            snapshot = self.snapshot(sku)
            row, job = snapshot["row"], snapshot["job"]
            self.assert_fresh(snapshot, expected)
            listed = bool(row["shopifyUrl"] or (job or {}).get("productId"))
            if all(row.get(key, "") == value for key, value in values.items()):
                return {"changed": False, "row": row, "shopifyUpdateNeeded": False}
            if action in {"correct-colour", "group-colours"}:
                self.check_colour_change(action, row, job, values)
            transaction_id = str(uuid.uuid4())
            describe = {"correct-price": lambda r: f"cost {r['costPrice']} selling {r['sellingPrice']}",
                        "correct-weight": lambda r: "null" if r.get("weightGrams") in (None, "") else str(r["weightGrams"]),
                        "correct-material": lambda r: r.get("material", ""),
                        "correct-colour": lambda r: r["colour"],
                        "group-colours": lambda r: r["colourGroup"]}[action]
            after = {**row, **values}
            event = self.event(now(), row["sku"], CORRECTIONS[action][1], describe(row), describe(after), transaction_id, reason)
            return {**self.commit(action, snapshot, expected, after, job, event, transaction_id), "shopifyUpdateNeeded": listed}

    def check_colour_change(self, action, row, job, values):
        after = {**row, **values}
        if "colourGroup" not in row:
            raise RegisterError("Only items saved with a colour can be corrected or grouped by colour")
        if not valid_colour(after["colour"]) or not re.fullmatch(GROUP_RULE, after["colourGroup"]):
            raise RegisterError("Use a plain colour name in English letters, up to 40 characters")
        if action == "group-colours" and (row["shopifyUrl"] or (job or {}).get("productId")):
            raise RegisterError("This SKU already has a Shopify listing; moving it to another item needs a manual plan")
        for other in self.other_colours(after):
            if same_colour(other["colour"], after["colour"]):
                raise RegisterError(f"{other['sku']} is already this item in {other['colour']}")

    def archive_leftover(self, sku):
        """Clear an old copy of a row that came back in its previous status folder.

        The latest completed transaction says which status is current. Any other copy
        must be byte-identical to a row that a completed transaction already replaced.
        """
        self.refuse_fixture()
        key = self.key(sku)
        with self.lock():
            if self.pending(sku):
                raise RegisterError("Recover the pending transaction for this SKU first")
            rows = {status: self.path(f"register/{status}/{key}.json") for status in STATUSES}
            rows = {status: path.read_bytes() for status, path in rows.items() if path.exists()}
            if len(rows) == 1:
                return {"changed": False, "row": self.snapshot(sku)["row"]}
            done = [item for item in (self.json(str(p.relative_to(self.root)))
                                      for p in sorted(self.path("agent/transactions").glob("*.json")))
                    if item.get("state") == "complete" and item.get("sku", "").upper() == sku.upper() and "after" in item]
            if not rows or not done:
                raise RegisterError("No completed transaction explains these rows; review them by hand")
            when = lambda item: datetime.fromisoformat(item["event"]["timestamp"])
            newest = [item for item in done if when(item) == max(map(when, done))]
            # Within one second, the last change is the one no other change started from.
            newest = [item for item in newest if not any(other["before"] == item["after"] for other in newest if other is not item)]
            if len(newest) != 1:
                raise RegisterError("The latest change is unclear; review these rows by hand")
            latest = newest[0]
            current = latest["after"]["productStatus"]
            if current not in rows or json.loads(rows[current]).get("submittedAt") != latest["after"]["submittedAt"]:
                raise RegisterError("The current row is missing or belongs to another submission; review it by hand")
            replaced = {}
            for status, content in rows.items():
                if status != current:
                    match = next((item for item in done if item["before"]["productStatus"] == status
                                  and item["beforeText"].encode() == content), None)
                    if not match:
                        raise RegisterError(f"The {status} copy differs from every replaced row; review it by hand")
                    replaced[status] = match["id"]
            for status, transaction_id in replaced.items():
                self.immutable(f"register/_replaced/agent-{transaction_id}/{key}.json", rows[status])
                self.fault("archive")
                self.immutable(f"log/agent-{uuid.uuid4()}-{key}.json", encoded(self.event(
                    now(), latest["after"]["sku"], "LEFTOVER_ROW_ARCHIVED", status, current, transaction_id)))
                self.fault("log")
                path = self.path(f"register/{status}/{key}.json")
                if path.read_bytes() != rows[status]:
                    raise RegisterError("The old copy changed before it was cleared")
                path.unlink()  # An exact copy was verified in _replaced first.
            return {"changed": True, "archived": sorted(replaced), "row": self.snapshot(sku)["row"]}

    def refuse_fixture(self):
        if self.path("settings.json").exists() and self.json("settings.json").get("fixtureKey"):
            raise RegisterError("Phone test records cannot enter the agent listing workflow")

    # Stock requests
    def request_sku(self, request_id):
        match = REQUEST_ID.fullmatch(request_id)
        if not match:
            raise RegisterError("Invalid stock request ID")
        return match[1].upper()

    def stock_request(self, request_id):
        """One pending client request, checked against its file name and its older siblings."""
        key = self.request_sku(request_id).lower()
        names = [p.name for p in self.path("stock-requests/PENDING").iterdir() if p.is_file()]
        if any(name.startswith(request_id) and name != request_id + ".json" for name in names):
            raise RegisterError("Possible conflict copy of this stock request")
        if request_id + ".json" not in names:
            raise RegisterError("No pending stock request has this ID")
        earlier = [n for n in names if n.endswith("-" + key + ".json") and n < request_id]
        if earlier:
            raise RegisterError("Handle this SKU's older request first: " + min(earlier).removesuffix(".json"))
        raw = self.path(f"stock-requests/PENDING/{request_id}.json").read_text()
        request = json.loads(raw)
        quantity = request.get("addQuantity") if isinstance(request, dict) else None
        if (not isinstance(request, dict) or str(request.get("sku", "")).lower() != key
                or request.get("requestId", request_id) != request_id
                or request.get("requestStatus", "PENDING") != "PENDING"
                or request.get("requestedStockStatus") not in {"IN_STOCK", "OUT_OF_STOCK"}
                or (quantity is not None and (type(quantity) is not int or quantity < 1
                                              or request["requestedStockStatus"] != "IN_STOCK"))):
            raise RegisterError("The stock request is malformed or does not match its file name")
        self.key(request["sku"])
        return request, raw

    def stock_queue(self):
        """Read-only list of pending requests, oldest first, with what is needed to act on each."""
        result = []
        for path in sorted(self.path("stock-requests/PENDING").glob("*.json")):
            if path.name.startswith("_"):
                continue
            item = {"requestId": path.stem}
            try:
                request = self.json(str(path.relative_to(self.root)))
                item.update({k: request.get(k) for k in ("sku", "requestedStockStatus", "addQuantity", "requestedAt")})
                self.stock_request(path.stem)
                snapshot = self.snapshot(request["sku"])
                row, job = snapshot["row"], snapshot["job"] or {}
                item.update(productStatus=row["productStatus"], stockStatus=row["stockStatus"], shopifyUrl=row["shopifyUrl"],
                            productId=job.get("productId"), rowSha256=snapshot["sha256"])
            except (RegisterError, OSError, ValueError) as error:
                item["problem"] = str(error)
            result.append(item)
        return result

    def stock_receipt(self, row, job, request, receipt):
        """The Shopify quantity was changed and read back before the request is recorded as done."""
        try:
            quantity, add = receipt["availableQuantity"], request.get("addQuantity")
            if (not recently_checked(receipt) or receipt["sku"] != row["sku"]
                    or not re.fullmatch(r"gid://shopify/Product/[0-9]+", receipt["productId"])
                    or (job or {}).get("productId", receipt["productId"]) != receipt["productId"]
                    or receipt["tracked"] is not True or type(quantity) is not int
                    or (quantity != 0 if request["requestedStockStatus"] == "OUT_OF_STOCK" else quantity < 1)
                    or ("colourGroup" in row and (not (job or {}).get("variantId") or receipt["variantId"] != job["variantId"]))
                    or (add is not None and (type(receipt["quantityBefore"]) is not int
                                             or quantity != receipt["quantityBefore"] + add))):
                raise ValueError()
        except (KeyError, TypeError, ValueError):
            raise RegisterError("Fresh Shopify stock verification is incomplete or does not match the request")

    def complete_stock(self, request_id, expected, receipt=None):
        """Record a request whose Shopify change is already made and verified."""
        self.refuse_fixture()
        with self.lock():
            sku = self.request_sku(request_id)
            if self.pending(sku):
                raise RegisterError("Recover the pending transaction for this SKU first")
            closed = self.closed_request(request_id, "COMPLETED")
            if closed:
                return closed
            request, raw = self.stock_request(request_id)
            snapshot = self.snapshot(sku)
            row, job = snapshot["row"], snapshot["job"]
            self.assert_fresh(snapshot, expected)
            if request.get("addQuantity") is not None and row["productStatus"] != "LIVE":
                raise RegisterError("Stock can only be added to a LIVE product")
            if row["shopifyUrl"] or (job or {}).get("productId"):
                self.stock_receipt(row, job, request, receipt)
            elif receipt is not None:
                raise RegisterError("This product has no Shopify listing recorded; do not supply a receipt")
            timestamp, transaction_id = now(), str(uuid.uuid4())
            after = {**row, "stockStatus": request["requestedStockStatus"], "lastStockUpdateAt": timestamp}
            quantity = request.get("addQuantity")
            event = self.event(timestamp, row["sku"], "STOCK_REQUEST_COMPLETED", row["stockStatus"], after["stockStatus"],
                               transaction_id, f"request {request_id}" + (f"; added {quantity}" if quantity else ""))
            return self.commit("complete-stock", snapshot, expected, after, job, event, transaction_id,
                               requestId=request_id, requestText=raw, stockReceipt=receipt)

    def reject_stock(self, request_id, reason):
        """Close a request without changing the product. Works when the product's row is gone."""
        if not isinstance(reason, str) or not reason.strip() or len(reason) > 4000:
            raise RegisterError("Give a short reason for rejecting the request")
        self.refuse_fixture()
        with self.lock():
            sku = self.request_sku(request_id)
            if self.pending(sku):
                raise RegisterError("Recover the pending transaction for this SKU first")
            closed = self.closed_request(request_id, "REJECTED")
            if closed:
                return closed
            request, raw = self.stock_request(request_id)
            key = self.key(sku)
            exists = any(self.path(f"register/{status}/{key}.json").exists() for status in STATUSES)
            previous = self.snapshot(sku)["row"]["stockStatus"] if exists else ""
            timestamp, transaction_id = now(), str(uuid.uuid4())
            event = self.event(timestamp, sku, "STOCK_REQUEST_REJECTED", previous, request["requestedStockStatus"],
                               transaction_id, reason)
            intent = {"version": 1, "id": transaction_id, "state": "pending", "action": "reject-stock", "sku": sku,
                      "event": event, "requestId": request_id, "requestText": raw, "operatorNotes": reason}
            self.immutable(f"agent/transactions/{transaction_id}.json", encoded(intent))
            self.fault("intent")
            return self.finish(intent)

    def closed_request(self, request_id, outcome):
        """Repeating a finished request is a no-op, never a second stock change."""
        if (not self.path(f"stock-requests/PENDING/{request_id}.json").exists()
                and self.path(f"stock-requests/{outcome}/{request_id}.json").exists()):
            return {"changed": False, "request": self.json(f"stock-requests/{outcome}/{request_id}.json")}
        return None

    def close_request(self, intent, outcome):
        """Outcome first, exact copy to _handled second, pending file last."""
        request_id, raw = intent["requestId"], intent["requestText"].encode()
        request = json.loads(raw)
        match = REQUEST_ID.fullmatch(request_id)
        if not match or match[1] != self.key(intent["sku"]) or str(request.get("sku", "")).lower() != match[1]:
            raise RegisterError("Invalid stock request in the transaction")
        pending = self.path(f"stock-requests/PENDING/{request_id}.json")
        if pending.exists() and pending.read_bytes() != raw:
            raise RegisterError("The stock request changed; no automatic overwrite")
        closed = {**request, "requestId": request_id, "requestStatus": outcome,
                  "processedAt": intent["event"]["timestamp"], "operatorNotes": intent.get("operatorNotes", "")}
        self.immutable(f"stock-requests/{outcome}/{request_id}.json", encoded(closed))
        self.fault("request_closed")
        self.immutable(f"stock-requests/_handled/agent-{intent['id']}/{request_id}.json", raw)
        if pending.exists():
            pending.unlink()  # An exact copy was verified in _handled first.
        return closed

    def complete_transaction(self, intent):
        self.atomic(f"agent/transactions/{intent['id']}.json", encoded({**intent, "state": "complete"}))

    def finish(self, intent, receipt=None):
        # Derive every path; never execute path strings from a journal file.
        transaction_id = str(uuid.UUID(intent["id"]))
        key = self.key(intent["sku"])
        if intent["action"] == "reject-stock":
            event = intent["event"]
            if event.get("sku") != intent["sku"] or event.get("eventType") != "STOCK_REQUEST_REJECTED":
                raise RegisterError("Invalid transaction intent")
            self.immutable(f"log/agent-{transaction_id}-{key}.json", encoded(event))
            self.fault("log")
            closed = self.close_request(intent, "REJECTED")
            self.complete_transaction(intent)
            return {"changed": True, "request": closed, "transactionId": transaction_id}
        before, after = intent["before"], intent["after"]
        correction = intent["action"] in CORRECTIONS
        allowed_changes = CORRECTIONS[intent["action"]][0] if correction else {"productStatus", "shopifyUrl", "publishedAt"}
        transitions = {"start": {("NEW", "IN_PROGRESS", "PROCESSING_STARTED")},
                       "ready": {("IN_PROGRESS", "READY_TO_PUBLISH", "SHOPIFY_URL_RECORDED"),
                                 ("READY_TO_PUBLISH", "READY_TO_PUBLISH", "SHOPIFY_URL_RECORDED")},
                       "publish": {("READY_TO_PUBLISH", "LIVE", "PRODUCT_PUBLISHED")},
                       "move-back": {("READY_TO_PUBLISH", "IN_PROGRESS", "STATUS_MOVED_BACK")},
                       "hold": {("LIVE", "IN_PROGRESS", "STATUS_MOVED_BACK")}}
        allowed = ({(status, status, CORRECTIONS[intent["action"]][1]) for status in STATUSES} if correction
                   else transitions.get(intent["action"], set()))
        # Rows written before weight/material existed gain the field when corrected.
        optional_keys = allowed_changes if correction else set()
        job = intent["jobAfter"]
        if ((set(before) - optional_keys) != (set(after) - optional_keys)
                or any(before[k] != after[k] for k in before if k not in allowed_changes)
                or (before["productStatus"], after["productStatus"], intent["event"]["eventType"]) not in allowed
                or before["sku"] != intent["sku"] or (job is None and not correction)
                or (job is not None and (job["submittedAt"] != before["submittedAt"] or job.get("sku") != before["sku"]))
                or intent["event"].get("sku") != before["sku"]
                or digest(intent["beforeText"].encode()) != intent["beforeSha256"]
                or json.loads(intent["beforeText"]) != before):
            raise RegisterError("Invalid transaction intent")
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
        if intent["action"] == "complete-stock":
            self.close_request(intent, "COMPLETED")
        elif not correction:
            self.atomic(f"agent/jobs/{key}.json", encoded(intent["jobAfter"]))
        self.complete_transaction(intent)
        return {"changed": True, "row": after, "transactionId": transaction_id}

    def recover(self, transaction_id, receipt=None):
        with self.lock():
            transaction_id = str(uuid.UUID(transaction_id))
            intent = self.json(f"agent/transactions/{transaction_id}.json")
            if intent["state"] == "complete":
                return {"changed": False, "row": intent.get("after")}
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
                     "writerBuild": OPERATOR_BUILD}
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
            # One item is one Shopify product, and each colour is a different variant of it.
            for other in snapshot.get("otherColours", []):
                if "productId" in patch and other["productId"] and other["productId"] != job["productId"]:
                    raise RegisterError(f"{other['sku']}, another colour of this item, belongs to a different Shopify product")
                if "variantId" in patch and other["variantId"] == job["variantId"]:
                    raise RegisterError(f"This Shopify variant already belongs to {other['sku']}")
            self.atomic(f"agent/jobs/{self.key(sku)}.json", encoded(job))
            return job


def correction_values(parser, register, args):
    """Turn what the user said into the exact fields one correction may change."""
    if args.action == "correct-material":
        if args.material is None:
            parser.error("--material is required; use an empty string to clear it")
        material = " ".join(re.sub(r"[\x00-\x1f\x7f]+", " ", args.material).split())
        if len(material) > 4000:
            raise RegisterError("Keep the material under 4000 characters")
        return {"material": material}
    if args.action == "correct-colour":
        if not args.colour:
            parser.error("--colour is required")
        return {"colour": " ".join(args.colour.split())}
    if args.action == "group-colours":
        if not args.same_item_as:
            parser.error("--same-item-as is required")
        other = register.snapshot(args.same_item_as)["row"]
        if "colourGroup" not in other or other["sku"].split("-")[1] != args.sku.upper().split("-")[1]:
            raise RegisterError("Choose another SKU in the same category that was saved with a colour")
        return {"colourGroup": other["colourGroup"]}
    if args.action == "correct-weight":
        if not (args.weight or "").strip():
            parser.error("--weight is required; use 'unknown' to clear it")
        return parse_weight(None if args.weight.strip().lower() == "unknown" else args.weight)
    if args.cost is None and args.selling is None:
        parser.error("--cost or --selling is required")
    row = register.snapshot(args.sku)["row"]
    prices = {"costPrice": row["costPrice"] if args.cost is None else rupees(args.cost),
              "sellingPrice": row["sellingPrice"] if args.selling is None else rupees(args.selling)}
    if money(prices["sellingPrice"]) <= money(prices["costPrice"]) and not args.allow_below_cost:
        raise RegisterError("The selling price would not be above cost. Confirm with the user, then add --allow-below-cost")
    return prices


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", default=DEFAULT_ROOT)
    parser.add_argument("action", choices=["queue", "snapshot", "start", "ready", "publish", "hold", "checkpoint", "recover", "retire-duplicate", "move-back", "archive-leftover",
                                           "correct-price", "correct-weight", "correct-material", "correct-colour", "group-colours", "stock-queue", "complete-stock", "reject-stock",
                                           "refresh-lookup"])
    parser.add_argument("--sku")
    parser.add_argument("--expected-sha256")
    parser.add_argument("--url")
    parser.add_argument("--receipt", type=Path)
    parser.add_argument("--patch", type=Path)
    parser.add_argument("--transaction-id")
    parser.add_argument("--duplicate-of")
    parser.add_argument("--cost")
    parser.add_argument("--selling")
    parser.add_argument("--allow-below-cost", action="store_true", help="only when the user confirmed selling at or below cost")
    parser.add_argument("--weight", help="item only, such as 500, 500g or 0.5kg; 'unknown' clears it")
    parser.add_argument("--material", help="client wording; an empty string clears it")
    parser.add_argument("--colour", help="plain colour name, such as Red or Navy Blue")
    parser.add_argument("--same-item-as", help="another SKU of the same item; joins its colour group")
    parser.add_argument("--request-id")
    parser.add_argument("--reason", default="")
    args = parser.parse_args()
    try:
        register = Register(args.root)
        receipt = json.loads(args.receipt.read_text()) if args.receipt else None
        if args.action == "queue":
            result = register.queue()
        elif args.action == "recover":
            result = register.recover(args.transaction_id, receipt)
        elif args.action == "refresh-lookup":
            with register.lock():
                pass  # Leaving the lock refreshes the list.
            saved = register.json(LOOKUP_PATH)
            result = {"live": len(saved["live"].split()), "otherPhotoRecords": len(saved["photos"].split())}
        elif args.action == "stock-queue":
            result = register.stock_queue()
        elif args.action in {"complete-stock", "reject-stock"}:
            if not args.request_id:
                parser.error("--request-id is required")
            result = (register.complete_stock(args.request_id, args.expected_sha256, receipt) if args.action == "complete-stock"
                      else register.reject_stock(args.request_id, args.reason))
        elif not args.sku:
            parser.error("--sku is required")
        elif args.action.startswith("correct-") or args.action == "group-colours":
            result = register.correct(args.action, args.sku, args.expected_sha256, correction_values(parser, register, args),
                                      reason=args.reason)
        elif args.action == "archive-leftover":
            result = register.archive_leftover(args.sku)
        elif args.action == "snapshot":
            result = register.snapshot(args.sku)
        elif args.action == "checkpoint":
            result = register.checkpoint(args.sku, args.expected_sha256, json.loads(args.patch.read_text()))
        elif args.action == "retire-duplicate":
            if not args.duplicate_of:
                parser.error("--duplicate-of is required")
            result = register.retire_duplicate(args.sku, args.expected_sha256, args.duplicate_of)
        else:
            result = register.transition(args.action, args.sku, args.expected_sha256, args.url, receipt, reason=args.reason)
        print(json.dumps(result, indent=2, ensure_ascii=False))
    except (RegisterError, OSError, ValueError, TypeError, KeyError) as error:
        parser.exit(1, f"{error}\n")


if __name__ == "__main__":
    main()
