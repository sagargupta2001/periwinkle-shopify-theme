"""Operator build 29 lookups: right product, no writes, and work that does not grow with the catalogue."""
import copy
import unittest

import build
import test_photo_links
from operations_config import ROOT_ID
from shortcutlib import named
from test_build import action_name
from test_photo_links import PreviewHarness

FIND, BROWSE, PHOTOS = build.OPERATOR_MENU
LABELS = build.STATUS_LABELS


def folder(name, children=()):
    return {"name": name, "children": list(children)}


def catalogue(rows, *, settings=None, extra=()):
    """rows: (sku, status) pairs. Each product has two originals; LIVE ones also have a cover."""
    register = {status: [{"name": "_keep.txt", "data": {}}] for status in build.STATUSES}
    galleries, assets = [], []
    for sku, status in rows:
        key = sku.lower()
        register[status].append({"name": key + ".json", "data": {
            "sku": sku, "costPrice": 100, "sellingPrice": 200, "productStatus": status, "stockStatus": "IN_STOCK",
            "shopifyUrl": "", "submittedAt": key, "publishedAt": "", "lastStockUpdateAt": "", "operatorNotes": "",
            "weightGrams": 500, "weightBasis": "item_only", "weightSource": "entered", "material": "Cotton"}})
        galleries.append({"name": key + ".json", "data": {
            "version": 2, "sku": sku, "submittedAt": key, "revision": "r", "state": "complete", "expectedCount": 2, "savedCount": 2,
            "sources": [{"assetId": str(i), "path": f"gallery-assets/{key}/r/{i}.jpg"} for i in (1, 2)],
            "cover": {"path": f"gallery-assets/{key}/cover.jpg", "mediaId": "m"} if status == "LIVE" else None,
            "imageApproval": "approved" if status == "LIVE" else "pending"}})
        assets.append(folder(key, [{"name": "cover.jpg", "data": f"{sku} cover"},
                                   folder("r", [{"name": f"{i}.jpg", "data": f"{sku} original {i}"} for i in (1, 2)])]))
    root = {"rootId": ROOT_ID, "schemaVersion": 2, "mode": "active", "minimumShortcutBuild": 22}
    return [{"name": "settings.json", "data": {**root, **(settings or {})}},
            folder("register", [folder(status, files) for status, files in register.items()] + [folder("_replaced")]),
            folder("galleries", galleries), folder("gallery-assets", assets), folder("gallery-history"),
            folder("products"), folder("log"), folder("views"), folder("agent", [folder("jobs"), folder("transactions")]),
            folder("stock-requests", [folder(name) for name in build.REQUEST_STATUSES]), *extra]


def run(tree, *menus, answers=(), choose=None, before_menu=None):
    h = PreviewHarness(tree, {"answers": list(answers), "listChoices": [choose] if choose else []}, menu_choices=list(menus))
    h.before_menu = before_menu and (lambda params: before_menu(h, params))
    h.run(build.operator_bundle({"filename": "test"}))
    return h


def details(h):
    return next((a for a in h.alert_details if a["title"].startswith("PBS-")), None)


def status_folder(h, status):
    register = next(x for x in h.root["children"] if x["name"] == "register")
    return next(x for x in register["children"] if x["name"] == status)["children"]


ROWS = [("PBS-SAR-001", "LIVE"), ("PBS-SAR-002", "NEW"), ("PBS-DUP-001", "LIVE"), ("PBS-SAR-010", "IN_PROGRESS"),
        ("PBS-SAR-0010", "READY_TO_PUBLISH")]


class QuickLookups(unittest.TestCase):
    def assert_read_only(self, h):
        self.assertEqual((h.saves, h.moves), ([], []))

    def test_find_opens_the_exact_product_in_every_status(self):
        for number, sku, status in [("1", "PBS-SAR-001", "LIVE"), ("2", "PBS-SAR-002", "NEW"), ("10", "PBS-SAR-010", "IN_PROGRESS")]:
            with self.subTest(sku=sku):
                h = run(catalogue(ROWS), FIND, "Saree (SAR)", "Finish", answers=[number])
                self.assertEqual(details(h)["title"], sku)
                self.assertIn("Status: " + status, details(h)["message"])
                self.assert_read_only(h)

    def test_find_reports_a_missing_product_and_ignores_conflict_copies(self):
        tree = catalogue(ROWS)
        new = next(x for x in tree[1]["children"] if x["name"] == "NEW")["children"]
        new += [{"name": "pbs-sar-003 2.json", "data": {}}, {"name": "pbs-sar-003 (conflict).json", "data": {}}]
        h = run(tree, FIND, "Saree (SAR)", answers=["3"])
        self.assertIn("Product not found", h.alerts)
        self.assertIsNone(details(h))
        self.assertTrue(h.exited)

    def test_leftover_copy_never_hides_the_furthest_status(self):
        tree = catalogue(ROWS + [("PBS-SAR-001", "READY_TO_PUBLISH")])
        h = run(copy.deepcopy(tree), FIND, "Saree (SAR)", "Finish", answers=["1"])
        self.assertIn("Status: LIVE", details(h)["message"])
        h = run(copy.deepcopy(tree), BROWSE, "All statuses", "All categories", "Finish", choose="PBS-SAR-001 · Live")
        self.assertEqual(sorted(h.variables["browserChoices"]), sorted(f"{sku} · {LABELS[status]}" for sku, status in ROWS))
        h = run(copy.deepcopy(tree), BROWSE, LABELS["READY_TO_PUBLISH"], "All categories", "Finish", choose="PBS-SAR-0010 · Ready to publish")
        self.assertEqual(h.variables["browserChoices"], ["PBS-SAR-0010 · Ready to publish"])

    def test_browse_filters_by_status_and_category_then_opens_the_chosen_product(self):
        for status, category, expected in [
                ("All statuses", "Saree (SAR)", {"PBS-SAR-001 · Live", "PBS-SAR-002 · New", "PBS-SAR-010 · In progress", "PBS-SAR-0010 · Ready to publish"}),
                ("Live", "All categories", {"PBS-SAR-001 · Live", "PBS-DUP-001 · Live"}),
                ("Live", "Dupatta (DUP)", {"PBS-DUP-001 · Live"})]:
            with self.subTest(status=status, category=category):
                pick = sorted(expected)[0]
                h = run(catalogue(ROWS), BROWSE, status, category, "Finish", choose=pick)
                self.assertEqual(set(h.variables["browserChoices"]), expected)
                self.assertEqual(details(h)["title"], pick.split(" ")[0])
                self.assert_read_only(h)
        h = run(catalogue(ROWS), BROWSE, "New", "Dupatta (DUP)")
        self.assertIn("No matching products", h.alerts)
        self.assertTrue(h.exited)

    def test_product_that_moves_while_the_list_is_open_is_found_again(self):
        # Choose from List has no hook, so move the row just after the last filter menu is answered:
        # the listing below still sees NEW, the file read afterwards does not.
        original = PreviewHarness.value
        tree = catalogue(ROWS)
        h = PreviewHarness(tree, {"listChoices": ["PBS-SAR-002 · New"]}, menu_choices=[BROWSE, "All statuses", "All categories", "Finish"])
        shortcut = build.operator_bundle({"filename": "test"})
        chooser = next(a for a in shortcut.actions if action_name(a) == "choosefromlist")
        def value(harness, item):
            if item is chooser["WFWorkflowActionParameters"]["WFInput"]:
                node = next(x for x in status_folder(h, "NEW") if x["name"] == "pbs-sar-002.json")
                status_folder(h, "NEW").remove(node)
                status_folder(h, "IN_PROGRESS").append({**node, "data": {**node["data"], "productStatus": "IN_PROGRESS"}})
            return original(harness, item)
        PreviewHarness.value = value
        try:
            h.run(shortcut)
        finally:
            PreviewHarness.value = original
        self.assertEqual(details(h)["title"], "PBS-SAR-002")
        self.assertIn("Status: IN_PROGRESS", details(h)["message"])

    def test_details_load_one_photo_and_photo_view_loads_all(self):
        for number, first in [("1", "PBS-SAR-001 cover"), ("2", "PBS-SAR-002 original 1")]:
            h = run(catalogue(ROWS), FIND, "Saree (SAR)", "Finish", answers=[number])
            self.assertEqual([[p["data"] for p in (group if isinstance(group, list) else [group])] for group in h.previews], [[first]])
        h = run(catalogue(ROWS), PHOTOS, "Saree (SAR)", "View photos", answers=["1"])
        shown = [p["data"] for group in h.previews for p in (group if isinstance(group, list) else [group])]
        self.assertEqual(set(shown), {"PBS-SAR-001 cover", "PBS-SAR-001 original 1", "PBS-SAR-001 original 2"})
        self.assert_read_only(h)

    def test_a_broken_setup_stops_before_any_lookup(self):
        cases = [("Operations setup differs", catalogue(ROWS, settings={"rootId": "other"})),
                 ("Update this shortcut", catalogue(ROWS, settings={"minimumShortcutBuild": build.OPERATOR_BUILD + 1})),
                 ("Operations folder needs setup", catalogue(ROWS)[1:]),
                 ("Operations folder is incomplete", [x for x in catalogue(ROWS) if x["name"] != "galleries"])]
        for alert, tree in cases:
            with self.subTest(alert=alert):
                h = run(tree, FIND, "Saree (SAR)", "Finish", answers=["1"])
                self.assertEqual(h.alerts, [alert])
                self.assertTrue(h.exited)

    def test_optional_photo_link_folder_is_only_opened_when_it_exists(self):
        self.assertEqual(details(run(catalogue(ROWS), FIND, "Saree (SAR)", "Finish", answers=["1"]))["title"], "PBS-SAR-001")
        extra = [folder("photo-links", [{"name": "pbs-min-900.json", "data": {}}]), folder("photo-pending")]
        self.assertEqual(details(run(catalogue(ROWS, extra=extra), FIND, "Saree (SAR)", "Finish", answers=["1"]))["title"], "PBS-SAR-001")
        unchecked = build.Store("Unchecked", {"filename": "test"}, build.BLUE, quick=True)
        with self.assertRaises(ValueError):
            build.quick_lookup.metadata_file(unchecked, "galleries", named("key"), "gallery")

    def test_work_does_not_grow_with_the_catalogue(self):
        """The cause of the build 28 delay: several actions for every file in every folder."""
        def count(size, *menus, **kwargs):
            rows = [(f"PBS-SAR-{i:03d}", build.STATUSES[i % 4]) for i in range(1, size + 1)]
            actions, original = [], test_photo_links.action_name
            test_photo_links.action_name = lambda a: actions.append(1) or original(a)
            try:
                h = run(catalogue(rows), *menus, **kwargs)
            finally:
                test_photo_links.action_name = original
            self.assertIsNotNone(details(h))
            return len(actions)
        for menus, kwargs in [((FIND, "Saree (SAR)", "Finish"), {"answers": ["3"]}),
                              ((BROWSE, "All statuses", "All categories", "Finish"), {"choose": "PBS-SAR-003 · Live"})]:
            small, large = count(8, *menus, **kwargs), count(400, *menus, **kwargs)
            self.assertEqual(small, large)
            self.assertLess(large, 400)


if __name__ == "__main__":
    unittest.main()
