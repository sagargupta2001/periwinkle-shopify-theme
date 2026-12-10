"""Execute generated phone editing flows: preserve unrelated originals and data."""
import copy
import json
import unittest

from build import BLUE, PURPLE, Store, client_register, work_on_product, new_product, update_stock, register
from operations_config import ROOT_ID
from drive_galleries import manage_source_gallery, show_drive_gallery
from test_photo_links import PreviewHarness


class PhoneGalleryEditing(unittest.TestCase):
    def staged_tree(self):
        self.client_tree()
        next(x for x in self.tree if x["name"] == "settings.json")["data"]["mode"] = "staging"

    def test_permanent_client_register_reads_real_staged_records(self):
        self.staged_tree()
        h = PreviewHarness(copy.deepcopy(self.tree), {"answers": ["1"]}, menu_choices=["Find a product", "Saree (SAR)", "Finish"])
        h.run(client_register({"filename": "Periwinkle Operations"}))
        self.assert_client_view(h)

    def test_staged_register_export_cannot_modify_derived_view_files(self):
        self.staged_tree()
        h = PreviewHarness(copy.deepcopy(self.tree), menu_choices=["Export to Numbers"])
        h.run(register({"filename": "Periwinkle Operations"}))
        self.assertIn("Product changes await cutover", h.alerts)
        self.assertEqual(h.saves, [])
        self.assertEqual(h.moves, [])

    def test_staged_operator_can_prepare_photos_without_row_submission_or_activity_writes(self):
        self.staged_tree()
        original_row = copy.deepcopy(self.row)
        h = PreviewHarness(copy.deepcopy(self.tree), {"answers": ["1", "verified physical label"],
             "listChoices": ["Photo 2"], "photoSelections": [[{"name": "correct", "extension": "jpeg"}]]},
             menu_choices=["View or manage product photos", "Saree (SAR)", "Manage product photos", "Replace one photo", "Save photo change"])
        h.run(work_on_product({"filename": "Periwinkle Operations"}))
        self.assertTrue(h.saves)
        self.assertTrue(all(path.startswith(("galleries/", "gallery-assets/", "gallery-history/")) for path, _ in h.saves))
        self.assertEqual(self.file(h, "register/NEW/pbs-sar-001.json")["data"], original_row)
        self.assertEqual(self.file(h, "galleries/pbs-sar-001.json")["data"]["savedCount"], 3)
        self.assertEqual(h.moves, [])

    def test_staged_product_writers_stop_before_changes(self):
        for action in ("Start a new product", "Add or fix a Shopify link", "Move a product back", "Correct a product's prices", "Correct a product weight", "Correct fabric / material"):
            self.staged_tree()
            h = PreviewHarness(copy.deepcopy(self.tree), menu_choices=[action])
            h.run(work_on_product({"filename": "Periwinkle Operations"}))
            self.assertIn("Product changes await cutover", h.alerts)
            self.assertEqual(h.saves, [])
            self.assertEqual(h.moves, [])
        for maker in (new_product, update_stock):
            self.staged_tree()
            h = PreviewHarness(copy.deepcopy(self.tree))
            h.run(maker({"filename": "Periwinkle Operations"}))
            self.assertIn("Operations setup differs", h.alerts)
            self.assertEqual(h.saves, [])

    def test_staged_operator_adds_first_gallery_without_resubmitting_existing_product(self):
        self.staged_tree()
        next(x for x in self.tree if x["name"] == "galleries")["children"] = []
        h = PreviewHarness(copy.deepcopy(self.tree), {"answers": ["1", "verified physical label"],
             "photoSelections": [[{"name": "body", "extension": "jpeg"}, {"name": "pallu", "extension": "png"}]]},
             menu_choices=["View or manage product photos", "Saree (SAR)", "Manage product photos", "Save complete gallery"])
        h.run(work_on_product({"filename": "Periwinkle Operations"}))
        self.assertEqual(self.file(h, "galleries/pbs-sar-001.json")["data"]["savedCount"], 2)
        self.assertTrue(all(path.startswith(("galleries/", "gallery-assets/", "gallery-history/")) for path, _ in h.saves))
        self.assertEqual(self.file(h, "register/NEW/pbs-sar-001.json")["data"], self.row)

    def client_tree(self):
        self.fixture(cover=False)
        for name in ("log", "views", "gallery-history", "agent/jobs", "agent/transactions",
                     "stock-requests/PENDING", "stock-requests/COMPLETED", "stock-requests/REJECTED"):
            self.folder(name)
        self.tree.append({"name": "settings.json", "data": {"rootId": ROOT_ID, "schemaVersion": 2, "mode": "active", "minimumShortcutBuild": 22}})

    def assert_client_view(self, h):
        details = next(x["message"] for x in h.alert_details if x["title"] == "PBS-SAR-001")
        for expected in ("Status: NEW", "Stock: IN_STOCK", "Cost: ₹100", "Selling: ₹200", "Photos: 3", "Cover: Pending", "500 g"):
            self.assertIn(expected, details)
        self.assertEqual(len(h.previews[0]), 3)
        self.assertEqual(h.saves, [])
        self.assertEqual(h.moves, [])

    def test_client_register_finds_current_product_and_shows_images_without_writes(self):
        self.client_tree()
        h = PreviewHarness(copy.deepcopy(self.tree), {"answers": ["1"]}, menu_choices=["Find a product", "Saree (SAR)", "Finish"])
        h.run(client_register({"filename": "test"}))
        self.assert_client_view(h)

    def test_client_register_browses_status_and_category_filters_without_writes(self):
        self.client_tree()
        h = PreviewHarness(copy.deepcopy(self.tree), menu_choices=["Browse products", "All statuses", "All categories", "Finish"])
        h.run(client_register({"filename": "test"}))
        self.assert_client_view(h)

    def fixture(self, count=3, cover=True):
        self.row = {"sku": "PBS-SAR-001", "submittedAt": "original", "costPrice": 100, "sellingPrice": 200,
                    "productStatus": "NEW", "stockStatus": "IN_STOCK", "shopifyUrl": "", "publishedAt": "",
                    "lastStockUpdateAt": "", "operatorNotes": "keep", "weightGrams": 500,
                    "weightBasis": "item_only", "weightSource": "category_estimate"}
        self.sources = [{"assetId": f"old-{i}", "path": f"gallery-assets/pbs-sar-001/old/{i}.png", "sha256": str(i) * 64}
                        for i in range(1, count + 1)]
        self.manifest = {"version": 2, "sku": "PBS-SAR-001", "submittedAt": "original", "revision": "old",
                         "state": "complete", "expectedCount": count, "savedCount": count, "sources": self.sources,
                         "generated": [{"view": "hero", "mediaId": "preserve-old-id"}] if cover else [],
                         "cover": {"assetId": "old-hero", "path": "gallery-assets/pbs-sar-001/old/hero.png",
                                   "sha256": "a" * 64, "view": "hero", "mediaId": "gid://shopify/MediaImage/123"} if cover else None,
                         "imageApproval": "approved" if cover else "pending", "extraMetadata": "retain in history"}
        self.tree = []
        for status in ("NEW", "IN_PROGRESS", "READY_TO_PUBLISH", "LIVE"):
            self.folder(f"register/{status}")
        self.put("register/NEW/pbs-sar-001.json", self.row)
        self.put("products/pbs-sar-001.json", {**self.row, "originalPhotoCount": count, "submissionExtra": "keep"})
        self.put("galleries/pbs-sar-001.json", self.manifest)
        for i, item in enumerate(self.sources, 1):
            self.put(item["path"], "original photo " + str(i))
        if cover:
            self.put("gallery-assets/pbs-sar-001/old/hero.png", "old generated hero")

    def folder(self, relative):
        children = self.tree
        for part in relative.split("/"):
            node = next((x for x in children if x["name"] == part), None)
            if node is None:
                node = {"name": part, "children": []}; children.append(node)
            children = node["children"]
        return children

    def put(self, path, data):
        parent, name = path.rsplit("/", 1)
        self.folder(parent).append({"name": name, "data": copy.deepcopy(data)})

    def file(self, harness, path):
        node = harness.root
        for part in path.split("/"):
            node = next(x for x in node["children"] if x["name"] == part)
        return node

    def run_edit(self, operation, photos=(), selected="Photo 2", confirm="Save photo change", color=PURPLE, hook=None):
        s = Store("Edit", {"filename": "test"}, color)
        row = {key: str(value) for key, value in self.row.items()}
        manage_source_gallery(s, "pbs-sar-001", row)
        harness = PreviewHarness(copy.deepcopy(self.tree), {"answers": ["wrong photo"], "listChoices": [selected],
                                 "photoSelections": [list(photos)]}, menu_choices=[operation, confirm])
        harness.before_menu = (lambda params: hook(harness, params)) if hook else None
        harness.run(s)
        return harness

    def test_replace_one_keeps_two_originals_hashes_and_submission_and_resets_cover(self):
        for color, actor in ((PURPLE, "client"), (BLUE, "operator")):
            self.fixture()
            h = self.run_edit("Replace one photo", [{"name": "replacement", "extension": "jpeg"}], color=color)
            current = self.file(h, "galleries/pbs-sar-001.json")["data"]
            self.assertEqual(current["sources"][0], self.sources[0])
            self.assertEqual(current["sources"][2], self.sources[2])
            self.assertNotEqual(current["sources"][1]["path"], self.sources[1]["path"])
            self.assertEqual(current["expectedCount"], 3)
            self.assertEqual(current["actor"], actor)
            self.assertIsNone(current["cover"])
            self.assertEqual(current["generated"], [])
            self.assertEqual(current["imageApproval"], "pending")
            self.assertEqual(self.file(h, self.sources[1]["path"])["data"], "original photo 2")
            history = [data for path, data in h.saves if path.endswith("-previous.json")]
            self.assertEqual(history, [self.manifest])
            self.assertEqual(len([path for path, _ in h.saves if path.startswith("gallery-assets/")]), 1)
            self.assertFalse(any(path.startswith(("register/", "products/")) for path, _ in h.saves))
            self.assertEqual(len(h.previews[0]), 1)
            self.assertEqual(len(h.previews[1]), 3)

    def test_remove_one_keeps_remaining_files_and_updates_current_count(self):
        self.fixture()
        h = self.run_edit("Remove one photo")
        current = self.file(h, "galleries/pbs-sar-001.json")["data"]
        self.assertEqual(current["sources"], [self.sources[0], self.sources[2]])
        self.assertEqual(current["savedCount"], 2)
        self.assertFalse(any(path.startswith("gallery-assets/") for path, _ in h.saves))
        self.assertEqual(self.file(h, self.sources[1]["path"])["data"], "original photo 2")
        viewer = Store("View after removal", {"filename": "test"}, BLUE)
        show_drive_gallery(viewer, "pbs-sar-001", submitted="original")
        h.run(viewer)
        self.assertEqual(h.variables["galleryPhotoCount"], 2)
        self.assertNotIn("Cover pending", h.alerts)

    def test_append_copies_only_new_photos_and_preserves_original_order(self):
        self.fixture()
        h = self.run_edit("Add photos", [{"name": "new1", "extension": "png"}, {"name": "new2", "extension": "jpg"}])
        current = self.file(h, "galleries/pbs-sar-001.json")["data"]
        self.assertEqual(current["sources"][:3], self.sources)
        self.assertEqual(current["savedCount"], 5)
        self.assertEqual(len([p for p, _ in h.saves if p.startswith("gallery-assets/")]), 2)
        self.assertEqual(current["cover"], self.manifest["cover"])
        self.assertEqual(current["coverState"], "retained_pending_review")
        self.assertEqual(current["imageApproval"], "pending")

    def test_append_keeps_cover_visible_for_both_roles_without_claiming_fresh_approval(self):
        for color in (PURPLE, BLUE):
            with self.subTest(color=color):
                self.fixture()
                h = self.run_edit("Add photos", [{"name": "dimensions", "extension": "jpeg"}], color=color)
                current = self.file(h, "galleries/pbs-sar-001.json")["data"]
                self.assertEqual(current["cover"], self.manifest["cover"])
                self.assertEqual(current["imageApproval"], "pending")
                self.assertNotIn("approval", current)
                self.assertEqual(current["savedCount"], 4)
                self.assertEqual(self.file(h, "gallery-assets/pbs-sar-001/old/hero.png")["data"], "old generated hero")
                viewer = Store("View retained cover", {"filename": "test"}, color)
                show_drive_gallery(viewer, "pbs-sar-001", submitted="original")
                before = len(h.previews)
                h.run(viewer)
                self.assertEqual(h.variables["galleryCoverStatus"], "Previous cover · source review pending")
                self.assertEqual(h.previews[before][0]["data"], "old generated hero")
                self.assertEqual(len(h.previews[before + 1]), 4)
                self.assertNotIn("Draft image", h.alerts)
                self.assertFalse(any(p.startswith(("register/", "products/")) for p, _ in h.saves))

    def test_append_without_cover_keeps_cover_pending(self):
        self.fixture(cover=False)
        h = self.run_edit("Add photos", [{"name": "dimensions", "extension": "jpeg"}])
        current = self.file(h, "galleries/pbs-sar-001.json")["data"]
        self.assertIsNone(current["cover"])
        self.assertEqual(current["imageApproval"], "pending")

    def test_cancel_keeps_current_manifest_and_approval(self):
        self.fixture()
        h = self.run_edit("Replace one photo", [{"name": "new", "extension": "jpg"}], confirm="Cancel")
        self.assertEqual(self.file(h, "galleries/pbs-sar-001.json")["data"], self.manifest)
        self.assertFalse(any(p.startswith(("galleries/", "gallery-history/", "log/", "products/", "register/")) for p, _ in h.saves))

    def test_removing_last_source_marks_photos_pending_without_deleting_it(self):
        self.fixture(count=1)
        h = self.run_edit("Remove one photo", selected="Photo 1")
        current = self.file(h, "galleries/pbs-sar-001.json")["data"]
        self.assertEqual(current["sources"], [])
        self.assertEqual(current["state"], "pending")
        self.assertEqual(current["verification"], "awaiting_sources")
        self.assertEqual(current["expectedCount"], 0)
        self.assertEqual(self.file(h, self.sources[0]["path"])["data"], "original photo 1")

    def test_concurrent_gallery_change_stops_commit(self):
        self.fixture()
        def hook(h, params):
            if "Save photo change" in params["WFMenuItems"]:
                self.file(h, "galleries/pbs-sar-001.json")["data"]["revision"] = "concurrent"
        h = self.run_edit("Remove one photo", hook=hook)
        self.assertIn("Gallery changed", h.alerts)
        self.assertFalse(any(p.startswith(("galleries/", "gallery-history/", "log/")) for p, _ in h.saves))

    def test_view_exposes_current_count_and_pending_cover_without_extra_alert(self):
        self.fixture(cover=False)
        s = Store("View", {"filename": "test"}, BLUE)
        show_drive_gallery(s, "pbs-sar-001", submitted="original")
        h = PreviewHarness(copy.deepcopy(self.tree)); h.run(s)
        self.assertEqual(h.variables["galleryPhotoCount"], 3)
        self.assertEqual(h.variables["galleryCoverStatus"], "Pending")
        self.assertNotIn("Cover pending", h.alerts)
        self.assertEqual(len(h.previews), 1)
        self.assertEqual(len(h.previews[0]), 3)
