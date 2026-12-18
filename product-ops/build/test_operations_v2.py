"""Exercise source identity, optional weights, root setup and migration on fixtures."""
import hashlib
import json
from pathlib import Path
import copy
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch
import build
import migrate_operations

from build import BLUE, Store, named, process_stock_requests
from drive_galleries import save_source_gallery, save_submission
from gallery_ops import Gallery, RegisterError
from migrate_operations import activate, inventory, stage, verify, reconcile_preparation
from operations_config import ROOT_ID, ROOT_NAME
import test_agent_register as fixtures
from test_photo_links import PreviewHarness
from weights import parse_weight, shipping_weight
from visual_register import CARD_PATTERN, refresh_cards, render, save_views, VIEW_PATH
from prepare_fixture import prepare


class WeightChecks(unittest.TestCase):
    def test_phone_weight_default_override_kg_blank_and_zero(self):
        for answer, grams, source in [("500", "500", "category_estimate"), ("00625", "625", "entered"),
                                       ("1.25 kg", "1250.0", "entered"), ("", "null", "unknown")]:
            with self.subTest(answer=answer):
                s = Store("Weight", {"filename": "test"}, BLUE)
                s.ask_weight(s.literal("PBS-SAR-001"))
                harness = PreviewHarness([], {"answers": [answer]})
                harness.run(s)
                self.assertEqual(harness.variables["weightGrams"], grams)
                self.assertEqual(harness.variables["weightSource"], source)
        s = Store("Weight", {"filename": "test"}, BLUE)
        s.ask_weight(s.literal("PBS-HFR-001"))
        harness = PreviewHarness([], {"answers": ["0"]})
        harness.run(s)
        self.assertTrue(harness.exited)
        self.assertIn("Weight must be positive", harness.alerts)
    def test_units_unknowns_and_invalid_values(self):
        self.assertEqual(parse_weight("0.75 kg")["weightGrams"], 750)
        self.assertEqual(parse_weight("500 g")["weightBasis"], "item_only")
        self.assertIsNone(parse_weight("")["weightGrams"])
        for value in (0, "0 kg", -1, "-1", True, "NaN", "1e3", "3 lb", "2,500"):
            with self.subTest(value=value), self.assertRaises(ValueError):
                parse_weight(value)

    def test_override_wins_and_variable_categories_have_no_invented_default(self):
        self.assertEqual(shipping_weight({"sku": "PBS-SAR-001"})["weightGrams"], 500)
        self.assertEqual(shipping_weight({"sku": "PBS-SAR-001", **parse_weight(620)})["weightGrams"], 620)
        self.assertEqual(shipping_weight({"sku": "PBS-SAR-001"})["weightSource"], "category_estimate")
        for category in ("HFR", "HOM", "RED"):
            self.assertIsNone(shipping_weight({"sku": f"PBS-{category}-001"})["weightGrams"])

    def test_shortcut_serializer_preserves_weights_and_reads_legacy_rows(self):
        base = {"sku": "PBS-SAR-001", "costPrice": 10, "sellingPrice": 20, "productStatus": "NEW",
                "stockStatus": "IN_STOCK", "shopifyUrl": "", "submittedAt": "date", "publishedAt": "",
                "lastStockUpdateAt": "", "operatorNotes": ""}
        for weight in ({}, parse_weight("0.625 kg")):
            s = Store("Writer", {"filename": "test"}, BLUE)
            fields = s.row_fields(named("row"))
            s.save_row("NEW", "pbs-sar-001", {**fields, "sellingPrice": "99"})
            harness = PreviewHarness([], {"row": {"data": {**base, **weight}}})
            harness.run(s)
            saved = json.loads(harness.saves[-1][1])
            self.assertEqual(saved["sellingPrice"], 99)
            self.assertEqual(saved["weightGrams"], weight.get("weightGrams"))
            if weight:
                self.assertEqual(saved["weightBasis"], "item_only")
                self.assertEqual(saved["weightSource"], "entered")


class PhoneFlowChecks(unittest.TestCase):
    def test_add_stock_records_delta_and_operator_keeps_it_on_completion(self):
        settings = {"rootId": ROOT_ID, "schemaVersion": 2, "mode": "active", "minimumShortcutBuild": 22}
        sku = "PBS-SKZ-017"
        row = {"sku": sku, "costPrice": 100, "sellingPrice": 200, "productStatus": "LIVE", "stockStatus": "IN_STOCK",
               "shopifyUrl": "https://periwinklebysherry.com/products/test", "submittedAt": "date", "publishedAt": "date",
               "lastStockUpdateAt": "", "operatorNotes": "", "initialQuantity": 2}
        registered = {"name": "register", "children": [{"name": status, "children": [
            {"name": "pbs-skz-017.json", "data": row}] if status == "LIVE" else []} for status in build.STATUSES]}
        h = PreviewHarness(self.complete_tree([{"name": "settings.json", "data": settings}, registered]),
                           {"answers": ["17", "3"]}, menu_choices=["Salwar Kameez (SKZ)", "Add stock to this SKU"])
        h.run(build.update_stock({"filename": "test"}))
        path, payload = next((p, d) for p, d in h.saves if p.startswith("stock-requests/PENDING/"))
        request = json.loads(payload)
        self.assertEqual((request["sku"], request["addQuantity"]), (sku, 3))
        self.assertFalse(any(p.startswith("register/") for p, _ in h.saves))
        operator = PreviewHarness(h.root["children"], menu_choices=["Shopify updated: complete"])
        operator.run(process_stock_requests({"filename": "test"}))
        self.assertIn("Add 3 to the SKU's current inventory", operator.menu_prompts[0])
        completed = next(json.loads(d) for p, d in operator.saves if p.startswith("stock-requests/COMPLETED/"))
        self.assertEqual(completed["addQuantity"], 3)
        saved = next(json.loads(d) for p, d in operator.saves if p.startswith("register/LIVE/"))
        self.assertEqual(saved["initialQuantity"], 2)

    def test_phone_startup_does_not_require_mac_scratch_but_still_checks_shared_agent_folders(self):
        settings = {"rootId": ROOT_ID, "schemaVersion": 2, "mode": "active", "minimumShortcutBuild": 22}
        tree = self.complete_tree([{"name": "settings.json", "data": settings}])
        agent = next(x for x in tree if x["name"] == "agent")
        agent["children"] = [x for x in agent["children"] if x["name"] != "tmp"]
        harness = PreviewHarness(copy.deepcopy(tree))
        harness.run(Store("Phone guard", {"filename": "test"}, BLUE, guard=True))
        self.assertFalse(harness.exited)
        self.assertEqual(harness.saves, [])
        for required in ("jobs", "transactions"):
            missing_tree = copy.deepcopy(tree)
            parent = next(x for x in missing_tree if x["name"] == "agent")
            parent["children"] = [x for x in parent["children"] if x["name"] != required]
            harness = PreviewHarness(missing_tree)
            harness.run(Store("Phone guard", {"filename": "test"}, BLUE, guard=True))
            self.assertTrue(harness.exited)
            self.assertIn("Operations folder is incomplete", harness.alerts)
            self.assertEqual(harness.saves, [])
    def test_cancelled_products_request_can_be_rejected_without_touching_another_product(self):
        settings = {"rootId": ROOT_ID, "schemaVersion": 2, "mode": "active", "minimumShortcutBuild": 22}
        request = {"sku": "PBS-SAR-999", "requestedStockStatus": "OUT_OF_STOCK", "requestedAt": "2026-12-08T12:00:00+05:30"}
        children = self.complete_tree([{"name": "settings.json", "data": settings},
                    {"name": "stock-requests", "children": [{"name": "PENDING", "children": [
                    {"name": "20261208120000-pbs-sar-999.json", "data": request}]}]}])
        harness = PreviewHarness(children, {"rowFile": {"data": {"sku": "PBS-SAR-001"}}, "rowStatus": "NEW"},
                                 menu_choices=["Reject missing product request"])
        harness.run(process_stock_requests({"filename": "test"}))
        rejected = [json.loads(data) for path, data in harness.saves if path.startswith("stock-requests/REJECTED/")]
        self.assertEqual([row["sku"] for row in rejected], ["PBS-SAR-999"])
        self.assertFalse(any(path.startswith("register/") for path, _ in harness.saves))
        self.assertEqual(harness.moves, ["20261208120000-pbs-sar-999.json"])

    def test_photo_repair_only_creates_a_missing_submission_marker(self):
        row = {"sku": "PBS-SAR-001", "costPrice": "10", "sellingPrice": "20", "submittedAt": "original"}
        for records, expected_saves in [([{ "name": "pbs-sar-001.json", "data": {"clientNote": "retain", **row}}], 0), ([], 1)]:
            s = Store("Resume", {"filename": "test"}, BLUE)
            save_submission(s, "pbs-sar-001", row, "3", only_if_missing=True)
            harness = PreviewHarness([{"name": "products", "children": records}])
            harness.run(s)
            self.assertEqual(len(harness.saves), expected_saves)
            if expected_saves:
                self.assertEqual(json.loads(harness.saves[0][1])["submittedAt"], "original")

    def test_replacing_phone_gallery_retains_the_entire_previous_manifest(self):
        previous = {"sku": "PBS-SAR-001", "submittedAt": "original", "cover": {"mediaId": "preserve"},
                    "imageApproval": "approved", "extra": {"keep": "all metadata"}}
        s = Store("History", {"filename": "test"}, BLUE)
        save_source_gallery(s, "pbs-sar-001", "PBS-SAR-001", "original", named("photos"), "1", reason="repair")
        harness = PreviewHarness([{"name": "galleries", "children": [{"name": "pbs-sar-001.json", "data": previous}]}],
                                 {"photos": [{"name": "one", "extension": "jpg"}]})
        harness.run(s)
        archived = [data for path, data in harness.saves if path.endswith("-previous.json")]
        self.assertEqual(archived, [previous])
        self.assertEqual(json.loads(harness.saves[-1][1])["imageApproval"], "pending")

    def complete_tree(self, children):
        required = {"products": [], "log": [], "views": [], "galleries": [], "gallery-assets": [], "gallery-history": [],
                    "register": ["NEW", "IN_PROGRESS", "READY_TO_PUBLISH", "LIVE"],
                    "stock-requests": ["PENDING", "COMPLETED", "REJECTED"], "agent": ["jobs", "transactions", "tmp"]}
        for name, subfolders in required.items():
            parent = next((x for x in children if x["name"] == name), None)
            if parent is None:
                parent = {"name": name, "children": []}; children.append(parent)
            for folder in subfolders:
                if not any(x["name"] == folder for x in parent["children"]):
                    parent["children"].append({"name": folder, "children": []})
        return children

    def test_missing_row_cannot_reuse_the_previous_requests_record(self):
        s = Store("Row guard", {"filename": "test"}, BLUE)
        s.require_row(s.literal("pbs-sar-999"), s.literal("PBS-SAR-999"))
        children = [{"name": "register", "children": [{"name": status, "children": []}
                    for status in ("NEW", "IN_PROGRESS", "READY_TO_PUBLISH", "LIVE")]}]
        harness = PreviewHarness(children, {"rowFile": {"data": {"sku": "PBS-SAR-001"}}, "rowStatus": "NEW"})
        harness.run(s)
        self.assertTrue(harness.exited)
        self.assertIn("Current row missing", harness.alerts)
        self.assertEqual(harness.saves, [])

    def test_stock_review_selects_the_oldest_request_despite_folder_order(self):
        settings = {"rootId": ROOT_ID, "schemaVersion": 2, "mode": "active", "minimumShortcutBuild": 22}
        rows = [{"name": "pbs-sar-001.json", "data": {"sku": "PBS-SAR-001", "stockStatus": "IN_STOCK"}},
                {"name": "pbs-sar-002.json", "data": {"sku": "PBS-SAR-002", "stockStatus": "IN_STOCK"}}]
        requests = [{"name": stamp + "-" + sku.lower() + ".json", "data": {"sku": sku, "requestedAt": stamp, "requestedStockStatus": "OUT_OF_STOCK"}}
                    for stamp, sku in (("20261208120000", "PBS-SAR-002"), ("20261207120000", "PBS-SAR-001"))]
        children = [{"name": "settings.json", "data": settings},
                    {"name": "stock-requests", "children": [{"name": "PENDING", "children": requests}]},
                    {"name": "register", "children": [{"name": status, "children": rows if status == "NEW" else []}
                     for status in ("NEW", "IN_PROGRESS", "READY_TO_PUBLISH", "LIVE")]}]
        harness = PreviewHarness(self.complete_tree(children), menu_choices=["Skip for now"])
        harness.run(process_stock_requests({"filename": "test"}))
        self.assertTrue(harness.menu_prompts[0].startswith("PBS-SAR-001"))
        self.assertEqual(harness.saves, [])

    def test_missing_wrong_and_incompatible_root_stop_before_writes(self):
        for settings in (None, {"rootId": "old"}, {"rootId": ROOT_ID, "schemaVersion": 2, "mode": "staging"},
                         {"rootId": ROOT_ID, "schemaVersion": 2, "mode": "active", "minimumShortcutBuild": build.BUILD + 1}):
            s = Store("Guard", {"filename": "test"}, BLUE, guard=True)
            children = [] if settings is None else [{"name": "settings.json", "data": settings}]
            harness = PreviewHarness(children)
            harness.run(s)
            self.assertTrue(harness.exited)
            self.assertEqual(harness.saves, [])
        s = Store("Guard", {"filename": "test"}, BLUE, guard=True)
        harness = PreviewHarness(self.complete_tree([{"name": "settings.json", "data": {"rootId": ROOT_ID, "schemaVersion": 2, "mode": "active", "minimumShortcutBuild": 22}}]))
        harness.run(s)
        self.assertFalse(harness.exited)

    def test_every_selected_original_is_saved_before_complete_manifest(self):
        s = Store("Gallery", {"filename": "test"}, BLUE)
        save_source_gallery(s, "pbs-sar-001", "PBS-SAR-001", "submission", named("photos"), "2")
        harness = PreviewHarness([], {"photos": [{"name": "one", "extension": "jpg"}, {"name": "two", "extension": "heic"}]})
        harness.run(s)
        sources = [(path, data) for path, data in harness.saves if path.startswith("gallery-assets/")]
        self.assertEqual(len(sources), 2)
        self.assertTrue(sources[0][0].endswith("/1.jpg"))
        self.assertTrue(sources[1][0].endswith("/2.heic"))
        manifest = json.loads(harness.saves[-1][1])
        self.assertEqual(manifest["expectedCount"], manifest["savedCount"])
        self.assertEqual(len(manifest["sources"]), 2)
        self.assertIsNone(manifest["cover"])
        self.assertEqual(manifest["imageApproval"], "pending")


class GalleryChecks(unittest.TestCase):
    def live_staged_cover_fixture(self):
        self.sources()
        (self.root / 'register/NEW/pbs-sar-001.json').unlink()
        self.row.update(productStatus='LIVE', shopifyUrl=self.url)
        self.write('register/LIVE/pbs-sar-001.json', self.row)
        self.write('settings.json', {'schemaVersion':2,'rootId':ROOT_ID,'mode':'staging'})
        self.gallery = Gallery(self.root, preparation=True)
        self.product = {'id':'gid://shopify/Product/123','status':'ACTIVE','handle':'test-saree',
                        'featuredMedia':{'id':'gid://shopify/MediaImage/123','status':'READY','image':{'url':'https://cdn.shopify.com/test.jpg'}},
                        'variants':{'nodes':[{'sku':self.sku}],'pageInfo':{'hasNextPage':False}}}

    def test_link_existing_live_cover_in_staging_preserves_sources_rows_and_album(self):
        self.live_staged_cover_fixture()
        preserved={str(p.relative_to(self.root)):p.read_bytes() for folder in ['register','products','photo-links','log'] for p in (self.root/folder).rglob('*') if p.is_file()}
        previous=self.gallery.inspect(self.sku)
        result=self.gallery.existing_cover(self.sku,self.register.snapshot(self.sku)['sha256'],previous['sha256'],self.product,self.hero,actor='operator',wording='link current cover for testing')
        self.assertEqual(result['sourceHashes'],previous['sourceHashes'])
        self.assertEqual(result['manifest']['cover']['mediaId'],self.product['featuredMedia']['id'])
        self.assertEqual(result['manifest']['approval']['scope'],'existing_shopify_cover')
        self.assertEqual(result['manifest']['generated'],[])
        self.assertEqual(preserved,{str(p.relative_to(self.root)):p.read_bytes() for folder in ['register','products','photo-links','log'] for p in (self.root/folder).rglob('*') if p.is_file()})
        from gallery_ops import validate_existing_cover
        validate_existing_cover(self.root,'pbs-sar-001',result['manifest'],self.row,inventory(self.root))
        self.assertEqual(result['manifest']['imageApproval'],'approved')

    def test_cover_link_rejects_wrong_sku_stale_gallery_and_default_staging_writers(self):
        self.live_staged_cover_fixture()
        snap=self.register.snapshot(self.sku); gallery=self.gallery.inspect(self.sku)
        with self.assertRaisesRegex(RegisterError,'staged'):
            with self.register.lock(): pass
        for product,expected in [(self.product,'missing'),({**self.product,'variants':{'nodes':[{'sku':'PBS-SAR-999'}],'pageInfo':{'hasNextPage':False}}},gallery['sha256'])]:
            with self.assertRaises(RegisterError):
                self.gallery.existing_cover(self.sku,snap['sha256'],expected,product,self.hero,actor='operator',wording='link cover')
        self.assertIsNone(self.gallery.inspect(self.sku)['manifest']['cover'])

    def test_existing_cover_does_not_authorize_new_publication_and_source_edits_invalidate_it(self):
        self.live_staged_cover_fixture()
        previous=self.gallery.inspect(self.sku)
        result=self.gallery.existing_cover(self.sku,self.register.snapshot(self.sku)['sha256'],previous['sha256'],self.product,self.hero,actor='operator',wording='link existing cover')
        with self.assertRaisesRegex(RegisterError,'needs approval'):
            self.register.publication_receipt(self.row,{'sourceGalleryRevision':result['manifest']['sourceRevision']},{'featuredMediaId':self.product['featuredMedia']['id']})
        edited=self.sources([self.image('new-source.png','red')])
        self.assertIsNone(edited['manifest']['cover'])
        self.assertEqual(edited['manifest']['imageApproval'],'pending')

    def setUp(self):
        fixtures.AgentRegister.setUp(self)
        self.gallery = Gallery(self.root)
        self.first = self.image("source.png", "blue")
        self.hero = self.image("hero.png", "green")

    write = fixtures.AgentRegister.write

    def image(self, name, color):
        from PIL import Image
        path = self.root / name
        Image.new("RGB", (20, 25), color).save(path)
        return path

    def sources(self, files=None, **kwargs):
        return self.gallery.sources(self.sku, self.register.snapshot(self.sku)["sha256"],
                                    self.gallery.inspect(self.sku)["sha256"], files or [self.first],
                                    actor="fixture client", reason="verified physical piece", **kwargs)

    def review(self, source):
        images = []
        for i, (view, color) in enumerate((("hero", "green"), ("side", "pink"), ("back", "orange"), ("detail", "white"))):
            path = self.hero if i == 0 else self.image(view + ".png", color)
            images.append({"view": view, "localPath": str(path), "sha256": hashlib.sha256(path.read_bytes()).hexdigest(),
                           "fileId": "gid://shopify/MediaImage/" + str(123 + i)})
        return {"sku": self.sku, "submittedAt": self.row["submittedAt"], "status": "approved",
                "sourceGalleryRevision": source["manifest"]["revision"], "sourceGalleryHashes": source["sourceHashes"],
                "orderedImages": images,
                "approval": {"recordedAt": "2026-12-08T00:00:00Z", "wording": "Approved fixture", "source": "test fixture"}}

    def test_originals_and_approved_cover_survive_temporary_working_file_cleanup(self):
        source = self.sources()
        result = self.gallery.generated(self.sku, self.register.snapshot(self.sku)["sha256"], source["sha256"], self.review(source), actor="fixture operator")
        self.hero.unlink()
        self.first.unlink()
        self.assertEqual(result["manifest"]["imageApproval"], "approved")
        self.assertTrue(self.gallery.file(self.sku, result["manifest"]["cover"]).exists())
        self.assertTrue(self.gallery.file(self.sku, result["manifest"]["sources"][0]).exists())

    def test_visual_register_refreshes_selected_cards_without_inspecting_other_galleries(self):
        other_sku = "PBS-SAR-002"
        new_sku = "PBS-SAR-003"
        other = {**self.row, "sku": other_sku}
        self.write("products/pbs-sar-002.json", other)
        self.write("register/NEW/pbs-sar-002.json", other)
        source = self.sources()
        html, problems = render(self.root)
        save_views(self.register, html, [*problems, f"{other_sku}: example existing problem"])
        old_other_card = next(card[0] for card in CARD_PATTERN.finditer(html) if card[3] == other_sku)
        new = {**self.row, "sku": new_sku}
        self.write("products/pbs-sar-003.json", new)
        self.write("register/NEW/pbs-sar-003.json", new)
        self.gallery.generated(self.sku, self.register.snapshot(self.sku)["sha256"],
                               source["sha256"], self.review(source), actor="fixture operator")
        with patch.object(Gallery, "inspect", autospec=True, side_effect=Gallery.inspect) as inspect:
            receipt = refresh_cards(self.root, [new_sku, self.sku.lower()])
        self.assertEqual([call.args[1] for call in inspect.call_args_list], [self.sku, new_sku])
        self.assertEqual(receipt, {"refreshedSkus": [self.sku, new_sku], "verified": True, "problems": []})
        view = self.register.path(VIEW_PATH).read_text()
        cards = {match[3]: match[0] for match in CARD_PATTERN.finditer(view)}
        self.assertEqual(list(cards), [self.sku, other_sku, new_sku])
        self.assertIn("Approved hero", cards[self.sku])
        self.assertEqual(cards[other_sku], old_other_card)
        self.assertIn(f"{other_sku}: example existing problem", view)

    def test_inspection_resolves_ordered_original_files_without_using_generated_cover(self):
        second = self.image("second-source.png", "red")
        source = self.sources([self.first, second])
        result = self.gallery.generated(self.sku, self.register.snapshot(self.sku)["sha256"],
                                        source["sha256"], self.review(source), actor="fixture operator")
        self.assertEqual(len(result["sourceFiles"]), 2)
        for file, expected in zip(result["sourceFiles"], source["sourceHashes"]):
            self.assertTrue(Path(file).is_absolute())
            self.assertEqual(hashlib.sha256(Path(file).read_bytes()).hexdigest(), expected)
        self.assertNotIn(str(self.gallery.file(self.sku, result["manifest"]["cover"])), result["sourceFiles"])

    def test_source_change_retains_history_invalidates_approval_and_rejects_stale_review(self):
        source = self.sources()
        review = self.review(source)
        generated = self.gallery.generated(self.sku, self.register.snapshot(self.sku)["sha256"], source["sha256"], review, actor="fixture operator")
        new_source = self.sources([self.image("new.png", "red")])
        self.assertEqual(new_source["manifest"]["generated"], [])
        self.assertIsNone(new_source["manifest"]["cover"])
        self.assertEqual(new_source["manifest"]["imageApproval"], "pending")
        self.assertTrue(list((self.root / "gallery-history/pbs-sar-001").glob("*-previous.json")))
        with self.assertRaises(RegisterError):
            self.gallery.generated(self.sku, self.register.snapshot(self.sku)["sha256"], new_source["sha256"], review, actor="fixture operator")

    def test_append_retains_cover_but_invalidates_old_source_approval_until_new_review(self):
        source = self.sources()
        old_review = self.review(source)
        generated = self.gallery.generated(self.sku, self.register.snapshot(self.sku)["sha256"],
                                          source["sha256"], old_review, actor="fixture operator")
        appended = self.sources([self.image("dimensions.png", "orange")], append=True)
        self.assertEqual(appended["manifest"]["cover"], generated["manifest"]["cover"])
        self.assertEqual(appended["manifest"]["coverState"], "retained_pending_review")
        self.assertEqual(appended["manifest"]["imageApproval"], "pending")
        self.assertNotIn("approval", appended["manifest"])
        self.assertEqual(appended["sourceHashes"][0], source["sourceHashes"][0])
        self.assertEqual(len(appended["sourceFiles"]), 2)
        self.assertTrue(self.gallery.file(self.sku, appended["manifest"]["cover"]).exists())
        html, _ = render(self.root)
        self.assertIn("Previous cover · source review pending", html)
        with self.assertRaises(RegisterError):
            self.gallery.generated(self.sku, self.register.snapshot(self.sku)["sha256"],
                                   appended["sha256"], old_review, actor="fixture operator")
        current_review = self.review(appended)
        reviewed = self.gallery.generated(self.sku, self.register.snapshot(self.sku)["sha256"],
                                         appended["sha256"], current_review, actor="fixture operator")
        self.assertEqual(reviewed["manifest"]["coverState"], "current")
        self.assertEqual(reviewed["manifest"]["imageApproval"], "approved")

    def test_duplicate_selection_and_cross_sku_assignment_are_rejected(self):
        with self.assertRaisesRegex(RegisterError, "duplicate"):
            self.sources([self.first, self.first])
        self.sources()
        other = {**self.row, "sku": "PBS-HFR-001"}
        self.write("products/pbs-hfr-001.json", other)
        self.write("register/NEW/pbs-hfr-001.json", other)
        with self.assertRaisesRegex(RegisterError, "already assigned"):
            self.gallery.sources(other["sku"], self.register.snapshot(other["sku"])["sha256"], "missing", [self.first], actor="fixture", reason="test")

    def test_explicit_removal_of_last_wrong_photo_leaves_a_recoverable_pending_gallery(self):
        source = self.sources()
        result = self.gallery.sources(self.sku, self.register.snapshot(self.sku)["sha256"], source["sha256"], [],
                                      remove=[source["manifest"]["sources"][0]["assetId"]], actor="fixture", reason="wrong assignment")
        self.assertEqual(result["manifest"]["state"], "pending")
        self.assertEqual(result["manifest"]["sources"], [])
        self.assertIsNone(result["manifest"]["cover"])
        self.assertTrue(self.gallery.file(self.sku, source["manifest"]["sources"][0]).exists())

    def test_cancelled_assignment_can_be_reused_for_the_explicitly_corrected_sku(self):
        self.sources()
        cancelled = self.root / "register/_cancelled/fixture"
        cancelled.mkdir(parents=True)
        (self.root / "register/NEW/pbs-sar-001.json").rename(cancelled / "pbs-sar-001.json")
        other = {**self.row, "sku": "PBS-HFR-001"}
        self.write("products/pbs-hfr-001.json", other)
        self.write("register/NEW/pbs-hfr-001.json", other)
        result = self.gallery.sources(other["sku"], self.register.snapshot(other["sku"])["sha256"], "missing", [self.first], actor="fixture", reason="corrected physical SKU")
        self.assertEqual(result["manifest"]["sku"], other["sku"])

    def test_path_escape_and_stale_gallery_fingerprint_are_rejected(self):
        source = self.sources()
        with self.assertRaises(RegisterError):
            self.gallery.file(self.sku, {"path": "gallery-assets/pbs-sar-001/../../settings.json"})
        with self.assertRaises(RegisterError):
            self.gallery.sources(self.sku, self.register.snapshot(self.sku)["sha256"], "missing", [self.hero], actor="fixture", reason="test")

    def test_visual_index_labels_snapshot_and_escapes_block_reason(self):
        self.sources()
        self.register.atomic("agent/jobs/pbs-sar-001.json", json.dumps({"stage": "blocked", "lastError": "<script>bad</script>"}).encode())
        html, problems = render(self.root)
        self.assertIn("Snapshot:", html)
        self.assertIn("Cover pending", html)
        self.assertIn("&lt;script&gt;bad&lt;/script&gt;", html)
        self.assertNotIn("<script>bad</script>", html)
        self.assertTrue(problems)


class WeightTransitionChecks(unittest.TestCase):
    setUp = fixtures.AgentRegister.setUp
    write = fixtures.AgentRegister.write
    move = fixtures.AgentRegister.move
    ready = fixtures.AgentRegister.ready
    receipt = fixtures.AgentRegister.receipt

    def test_weight_survives_start_ready_publish_and_wrong_shopify_weight_is_rejected(self):
        weight = parse_weight("625 g")
        self.write("register/NEW/pbs-sar-001.json", {**self.row, **weight})
        self.ready()
        with self.assertRaisesRegex(RegisterError, "weight"):
            self.move("publish", receipt=self.receipt(weightGrams=624, weightUnit="GRAMS"))
        self.move("publish", receipt=self.receipt(weightGrams=625, weightUnit="GRAMS"))
        final = self.register.snapshot(self.sku)["row"]
        self.assertEqual({k: final[k] for k in weight}, weight)

    def test_new_furnishing_publication_requires_individual_weight(self):
        self.sku = "PBS-HFR-001"
        self.row = {**self.row, "sku": self.sku}
        self.write("products/pbs-hfr-001.json", self.row)
        self.write("register/NEW/pbs-hfr-001.json", self.row)
        self.ready()
        with self.assertRaisesRegex(RegisterError, "individual"):
            self.move("publish", receipt=self.receipt())


class MigrationChecks(unittest.TestCase):
    def prepared_fixture(self, existing=False, live=False):
        row = {"sku": "PBS-SAR-501", "submittedAt": "original", "productStatus": "NEW", "costPrice": 100,
               "sellingPrice":250,"stockStatus":"IN_STOCK","shopifyUrl":"","publishedAt":"",
               "lastStockUpdateAt":"","operatorNotes":""}
        if live:
            row.update(productStatus='LIVE', shopifyUrl='https://periwinklebysherry.com/products/test-saree')
        (self.source / f"register/{row['productStatus']}/pbs-sar-501.json").write_text(json.dumps(row))
        (self.source / 'products/pbs-sar-501.json').write_text(json.dumps(row))
        if existing:
            (self.source / "galleries/pbs-sar-501.json").write_text('{"previous":"legacy gallery"}')
        receipt = stage(self.source, self.target, self.backup)
        asset = self.target / "gallery-assets/pbs-sar-501/prepared/1.png"
        asset.parent.mkdir(parents=True)
        asset.write_bytes(b"prepared original bytes")
        gallery = {"version": 2, "sku": row["sku"], "submittedAt": "original", "revision": "prepared",
                   "state":"complete","verification":"confirmed",
                   "sources": [{"path": "gallery-assets/pbs-sar-501/prepared/1.png"}],
                   "savedCount": 1, "expectedCount": 1, "cover": None, "generated": [], "imageApproval": "pending"}
        (self.target / "galleries/pbs-sar-501.json").write_text(json.dumps(gallery))
        return receipt

    def test_verified_existing_shopify_cover_survives_staged_reconciliation_and_refresh(self):
        receipt = self.prepared_fixture(live=True)
        from PIL import Image
        cover = self.backup.parent / 'existing-cover.png'
        Image.new('RGB',(20,25),'purple').save(cover)
        gallery = Gallery(self.target, preparation=True)
        product = {'id':'gid://shopify/Product/123','status':'ACTIVE','handle':'test-saree',
                   'variants':{'nodes':[{'sku':'PBS-SAR-501'}],'pageInfo':{'hasNextPage':False}},
                   'featuredMedia':{'id':'gid://shopify/MediaImage/123','status':'READY','image':{'url':'https://cdn.shopify.com/test.png'}}}
        linked = gallery.existing_cover('PBS-SAR-501',gallery.register.snapshot('PBS-SAR-501')['sha256'],
                 gallery.inspect('PBS-SAR-501')['sha256'],product,cover,actor='operator',wording='link existing cover')
        receipt = reconcile_preparation(receipt,self.backup.parent/'cover-backup')
        refreshed = stage(self.source,self.target,self.backup.parent/'refreshed-backup',previous=receipt)
        self.assertTrue(verify(refreshed)['verified'])
        self.assertEqual(gallery.inspect('PBS-SAR-501')['manifest']['cover'],linked['manifest']['cover'])

    def test_explicit_preparation_reconciliation_and_refresh_retain_photos_and_refresh_prices(self):
        receipt = self.prepared_fixture()
        with self.assertRaisesRegex(ValueError, "staged files"):
            verify(receipt)
        receipt = reconcile_preparation(receipt, self.backup.parent / "prepared-backup")
        rowpath = self.source / "register/NEW/pbs-sar-501.json"
        row = json.loads(rowpath.read_text()); row["costPrice"] = 125
        rowpath.write_text(json.dumps(row))
        refreshed = stage(self.source, self.target, self.backup.parent / "refresh-backup", previous=receipt)
        self.assertEqual((self.target / "gallery-assets/pbs-sar-501/prepared/1.png").read_bytes(), b"prepared original bytes")
        self.assertEqual(json.loads((self.target / "register/NEW/pbs-sar-501.json").read_text())["costPrice"], 125)
        self.assertTrue(verify(refreshed)["verified"])

    def test_prepared_manifest_supersedes_unchanged_source_gallery_and_rejects_asset_tampering(self):
        receipt = self.prepared_fixture(existing=True)
        receipt = reconcile_preparation(receipt, self.backup.parent / "prepared-backup")
        asset = self.target / "gallery-assets/pbs-sar-501/prepared/1.png"
        original = asset.read_bytes(); asset.write_bytes(b'tampered')
        with self.assertRaisesRegex(ValueError, "Immutable"):
            reconcile_preparation(receipt, self.backup.parent / "tampered-backup")
        asset.write_bytes(original)
        refreshed = stage(self.source, self.target, self.backup.parent / "refresh-backup", previous=receipt)
        self.assertEqual(json.loads((self.target / 'galleries/pbs-sar-501.json').read_text())['revision'], 'prepared')
        self.assertTrue(verify(refreshed)['verified'])

    def test_preparation_cannot_accept_record_tampering_or_reassigned_submission(self):
        receipt = self.prepared_fixture()
        row = self.target / "register/NEW/pbs-sar-501.json"
        before = row.read_bytes(); row.write_text('{}')
        with self.assertRaisesRegex(ValueError, "Unapproved staged change"):
            reconcile_preparation(receipt, self.backup.parent / "bad-backup")
        row.write_bytes(before)
        original = self.source / "register/NEW/pbs-sar-501.json"
        changed = json.loads(original.read_text()); changed['submittedAt'] = 'resubmitted'
        original.write_text(json.dumps(changed))
        with self.assertRaisesRegex(ValueError, "submission changed"):
            reconcile_preparation(receipt, self.backup.parent / "bad-backup2")

    def test_handoff_files_and_verified_installer_removals_survive_refresh(self):
        old = self.source / "shortcuts/client-build-20/old.shortcut"
        old.parent.mkdir(parents=True); old.write_bytes(b'old installer')
        receipt = stage(self.source, self.target, self.backup)
        old.unlink(); (self.target / "shortcuts/client-build-20/old.shortcut").unlink()
        handoff = self.target / "Shortcut Exchange/From Client/reference.shortcut"
        handoff.parent.mkdir(parents=True, exist_ok=True)
        handoff.write_bytes(b'client export')
        receipt = reconcile_preparation(receipt, self.backup.parent / "handoff-backup")
        refreshed = stage(self.source, self.target, self.backup.parent / "refresh-backup", previous=receipt)
        self.assertEqual(handoff.read_bytes(), b'client export')
        self.assertTrue(verify(refreshed)["verified"])

    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        base = Path(self.temp.name)
        self.source, self.target, self.backup = base / "old", base / ROOT_NAME, base / "backup"
        subprocess.run([sys.executable, str(Path(__file__).with_name("setup_folder.py")), str(self.source)], check=True, capture_output=True)
        (self.source / "sku-start.json").write_text('{"SAR":500,"HOM":12}')
        (self.source / "products/pbs-sar-501.json").write_text('{"sku":"PBS-SAR-501","stockStatus":"OUT_OF_STOCK"}')

    def test_snapshot_preserves_every_original_and_never_activates_the_root(self):
        before = inventory(self.source)
        receipt = stage(self.source, self.target, self.backup)
        self.assertEqual(before, inventory(self.source))
        self.assertEqual(before, inventory(self.backup))
        self.assertEqual(json.loads((self.target / "sku-start.json").read_text())["SAR"], 500)
        self.assertEqual(json.loads((self.target / "sku-start.json").read_text())["HFR"], 0)
        self.assertEqual(json.loads((self.target / "settings.json").read_text())["mode"], "staging")
        self.assertTrue(verify(receipt)["verified"])
        (self.source / "log/later.json").write_text("{}")
        with self.assertRaisesRegex(ValueError, "changed"):
            verify(receipt)

    def test_conflicting_target_pending_transaction_and_symlink_stop_migration(self):
        (self.source / "agent/transactions/pending.json").write_text('{"state":"pending"}')
        with self.assertRaisesRegex(ValueError, "pending"):
            stage(self.source, self.target, self.backup)
        (self.source / "agent/transactions/pending.json").unlink()
        (self.target / "products").mkdir(parents=True)
        (self.target / "products/pbs-sar-501.json").write_text("different")
        with self.assertRaisesRegex(ValueError, "differs"):
            stage(self.source, self.target, self.backup)
        (self.source / "link").symlink_to(self.target)
        with self.assertRaisesRegex(ValueError, "symlink"):
            inventory(self.source)

    def test_refresh_reconciles_source_status_moves_and_archives_inactive_copy(self):
        old = self.source / "register/NEW/pbs-sar-501.json"
        old.write_text('{"sku":"PBS-SAR-501","productStatus":"NEW"}')
        receipt = stage(self.source, self.target, self.backup)
        (self.source / "register/IN_PROGRESS/pbs-sar-501.json").write_text('{"sku":"PBS-SAR-501","productStatus":"IN_PROGRESS"}')
        old.unlink()
        refreshed = stage(self.source, self.target, self.backup.parent / "backup2", previous=receipt)
        self.assertFalse((self.target / "register/NEW/pbs-sar-501.json").exists())
        self.assertTrue((self.target / "register/IN_PROGRESS/pbs-sar-501.json").exists())
        self.assertTrue(list((self.target / "migration").glob("before-refresh-*/register/NEW/pbs-sar-501.json")))
        self.assertTrue(verify(refreshed)["verified"])

    def test_phone_fixture_does_not_change_production_data_or_invalidate_snapshot(self):
        receipt = stage(self.source, self.target, self.backup)
        settings_before = (self.target / "settings.json").read_bytes()
        fixture = prepare(self.target)
        self.assertEqual((self.target / "settings.json").read_bytes(), settings_before)
        self.assertEqual(json.loads((fixture / "settings.json").read_text())["fixtureKey"], "periwinkle-build22-fixture")
        self.assertTrue(verify(receipt)["verified"])
        with patch.object(build, "BUILD_FIXTURE", True):
            bundle = build.client_bundle({"filename": ROOT_NAME, "account": "fixture"})
            self.assertEqual(bundle.name, "Periwinkle - Client Test")
            fixture_roots = {a["WFWorkflowActionParameters"]["UUID"] for a in bundle.actions
                             if a["WFWorkflowActionIdentifier"].endswith("documentpicker.open")
                             and a["WFWorkflowActionParameters"]["WFGetFilePath"]["Value"]["string"] == "testing/build-22"}
            for action in bundle.actions:
                if action["WFWorkflowActionIdentifier"].endswith("documentpicker.save"):
                    self.assertIn(action["WFWorkflowActionParameters"]["WFFolder"]["Value"]["OutputUUID"], fixture_roots)

    def test_activation_needs_phone_evidence_and_rolls_back_failed_mode_switch(self):
        receipt = stage(self.source, self.target, self.backup)
        pointer = self.backup.parent / "root-config.json"
        references = [{"filename": ROOT_NAME, "account": "client"}, {"filename": ROOT_NAME, "account": "operator"}]
        evidence = {"migrationId": receipt["id"], "clientBuild": build.BUILD, "operatorBuild": build.BUILD,
                    "writersStopped": True, "clientToOperator": True, "operatorToClient": True, "oldShortcutsRetired": True}
        original_replace = migrate_operations.os.replace
        def fail_mode(source, destination):
            if Path(destination).resolve() == self.target.resolve() / "settings.json":
                raise OSError("fixture mode write failure")
            return original_replace(source, destination)
        with patch.object(migrate_operations, "ROOT_CONFIG", pointer):
            with self.assertRaisesRegex(ValueError, "phone tests"):
                activate(receipt, {**evidence, "clientToOperator": False}, "client", "operator")
            self.assertFalse(pointer.exists())
            with patch.object(build, "read_folder_reference", side_effect=references), patch.object(migrate_operations.os, "replace", side_effect=fail_mode):
                with self.assertRaises(OSError):
                    activate(receipt, evidence, "client", "operator")
            self.assertFalse(pointer.exists())
            self.assertEqual(json.loads((self.target / "settings.json").read_text())["mode"], "staging")
            with patch.object(build, "read_folder_reference", side_effect=references):
                activate(receipt, evidence, "client", "operator")
            self.assertEqual(json.loads(pointer.read_text())["activeRoot"], str(self.target.resolve()))
