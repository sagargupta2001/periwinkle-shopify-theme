"""Compact context must retain blocks, stale-source detection and API failures."""
import hashlib
import json
from pathlib import Path
import sys
import tempfile
import unittest
from unittest.mock import patch

SKILL = Path(__file__).resolve().parents[2] / ".claude/skills/add-products"
sys.path.insert(0, str(SKILL))
from product_context import current_context, queue_context, record_evidence, workdir
from register_ops import Register


class ProductContext(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        self.processing = self.root / "local-processing"
        for folder in ["products", "log", "photo-links", "photo-pending", "register/_replaced", "agent/jobs",
                       "agent/transactions", "stock-requests/PENDING", "galleries",
                       *["register/" + s for s in ["NEW", "IN_PROGRESS", "READY_TO_PUBLISH", "LIVE"]]]:
            (self.root / folder).mkdir(parents=True)
        self.register = Register(self.root)

    def write(self, relative, value):
        path = self.root / relative
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(json.dumps(value))

    def row(self, number, status="NEW", stage=None, hold=False):
        sku = f"PBS-MIN-{number:03}"
        row = {"sku": sku, "submittedAt": "2026-12-01T12:00:00+05:30", "productStatus": status,
               "costPrice": 100, "sellingPrice": 200, "stockStatus": "IN_STOCK", "shopifyUrl": "",
               "publishedAt": "", "lastStockUpdateAt": "", "operatorNotes": "retain me"}
        self.write(f"products/{sku.lower()}.json", row)
        self.write(f"register/{status}/{sku.lower()}.json", row)
        if stage:
            self.write(f"agent/jobs/{sku.lower()}.json", {"sku": sku, "submittedAt": row["submittedAt"],
                       "stage": stage, "lastError": "physical identity unclear", "manualHold": hold})
        return row

    def gallery(self, row):
        relative = f"gallery-assets/{row['sku'].lower()}/source.jpeg"
        path = self.root / relative
        path.parent.mkdir(parents=True)
        path.write_bytes(b"source-original")
        self.write(f"galleries/{row['sku'].lower()}.json", {"sku": row["sku"], "submittedAt": row["submittedAt"],
                   "revision": "rev1", "state": "complete", "verification": "confirmed",
                   "expectedCount": 1, "savedCount": 1, "sources": [{"path": relative}]})

    def test_queue_filters_blocks_and_holds_without_losing_reason_or_pending_request(self):
        self.row(1)
        self.row(2, "IN_PROGRESS", "blocked")
        self.row(3, "IN_PROGRESS", "blocked", True)
        self.row(4, "IN_PROGRESS", "draft_created")
        self.write("stock-requests/PENDING/x.json", {"sku": "PBS-MIN-001", "requestedStockStatus": "OUT_OF_STOCK"})
        compact = queue_context(self.register)
        self.assertEqual([x["sku"] for x in compact["eligible"]], ["PBS-MIN-001", "PBS-MIN-004"])
        self.assertEqual((compact["blockedCount"], compact["heldCount"]), (1, 1))
        self.assertEqual(len(compact["pendingStockRequests"]), 1)
        self.assertNotIn("blocked", compact)
        detail = queue_context(self.register, True)
        self.assertEqual(detail["blocked"][0]["reason"], "physical identity unclear")

    def test_blocked_context_does_not_read_source_assets_or_write_anything(self):
        row = self.row(2, "IN_PROGRESS", "blocked")
        before = {p.relative_to(self.root): p.read_bytes() for p in self.root.rglob("*") if p.is_file()}
        with patch("product_context.Gallery.inspect", side_effect=AssertionError("must not hydrate")):
            result = current_context(self.register, row["sku"], self.processing)
        self.assertIn("blocked", result["nextAction"])
        self.assertEqual(before, {p.relative_to(self.root): p.read_bytes() for p in self.root.rglob("*") if p.is_file()})

    def test_current_detects_changed_source_and_generated_bytes_without_inventing_approval(self):
        row = self.row(1)
        self.gallery(row)
        generated = self.root / "hero.png"
        generated.write_bytes(b"generated")
        folder = workdir(row, self.processing)
        folder.mkdir(parents=True)
        review = {"sku": row["sku"], "submittedAt": row["submittedAt"], "status": "pending",
                  "sourceGalleryRevision": "rev1", "sourceGalleryHashes": [hashlib.sha256(b"source-original").hexdigest()],
                  "orderedImages": [{"view": "hero", "localPath": str(generated),
                                     "sha256": hashlib.sha256(b"generated").hexdigest()}]}
        (folder / "image-review.json").write_text(json.dumps(review))
        result = current_context(self.register, row["sku"], self.processing)
        self.assertTrue(result["review"]["sourceBindingsCurrent"])
        self.assertTrue(result["review"]["generatedBytesMatch"])
        self.assertEqual(result["review"]["status"], "pending")
        self.assertIsNone(result["review"]["approval"])
        source = Path(result["gallery"]["sourceFiles"][0])
        source.write_bytes(b"corrected-source")
        generated.write_bytes(b"different-generated")
        stale = current_context(self.register, row["sku"], self.processing)
        self.assertFalse(stale["review"]["sourceBindingsCurrent"])
        self.assertFalse(stale["review"]["generatedBytesMatch"])

    def test_evidence_preserves_partial_success_and_all_errors_and_previous_response(self):
        row = self.row(1)
        payload = {"data": {"productCreate": {"product": {"id": "gid://shopify/Product/123"}, "userErrors": []},
                            "fileUpdate": {"mediaUserErrors": [{"message": "not ready"}]}},
                   "errors": [{"message": "another root failed"}]}
        result = record_evidence(self.register, row["sku"], "mutation.json", payload, self.processing)
        self.assertFalse(result["ok"])
        self.assertEqual(len(result["errors"]), 2)
        self.assertEqual(json.loads(Path(result["evidencePath"]).read_text()), payload)
        success = {"data": {"fileUpdate": {"userErrors": []}}}
        self.assertTrue(record_evidence(self.register, row["sku"], "mutation.json", success, self.processing)["ok"])
        previous = list(Path(result["evidencePath"]).parent.glob("mutation-previous-*.json"))
        self.assertEqual(len(previous), 1)
        self.assertEqual(json.loads(previous[0].read_text()), payload)
        self.assertFalse(record_evidence(self.register, row["sku"], "tool-error.json", {"isError": True}, self.processing)["ok"])

    def test_evidence_cannot_escape_workdir(self):
        row = self.row(1)
        for name in ["../outside.json", "/tmp/outside.json", "nested/x.json"]:
            with self.subTest(name=name), self.assertRaises(ValueError):
                record_evidence(self.register, row["sku"], name, {}, self.processing)
        self.assertFalse(self.processing.exists())


if __name__ == "__main__":
    unittest.main()
