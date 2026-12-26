"""Client lookups: the right product, the right record saved, and work that does not grow with the catalogue."""
import json
import unittest

import build
import test_photo_links
from test_photo_links import PreviewHarness
from test_quick_lookup import ROWS, catalogue, details, folder, with_list

SAREE = "Saree (SAR)"
FLOWS = dict(build.CLIENT_MENU)
PHOTO = [{"name": "one", "extension": "jpg", "data": "photo"}]


def settings():
    return {"newProductCategories": {code: "enabled" for _, code in build.CATEGORIES}}


def run(flow, tree, *menus, answers=(), photos=(), choose=None):
    h = PreviewHarness(tree, {"answers": list(answers), "photoSelections": [list(photos)] if photos else [],
                              "listChoices": [choose] if choose else []}, menu_choices=list(menus))
    h.run(FLOWS[flow]({"filename": "test"}))
    return h


def tree(rows=ROWS, live=None, drop=()):
    """live: what the agent helper's list names; None means a correct list, False means no list."""
    result = catalogue(rows, settings=settings(), extra=[folder("photo-links"), folder("photo-pending")])
    result.append({"name": "sku-start.json", "data": {code: 1 for _, code in build.CATEGORIES}})
    next(x for x in result if x["name"] == "products")["children"].append(folder("_retired"))
    if live is not False:
        with_list(result, [sku for sku, status in rows if status == "LIVE"] if live is None else live)
    return [x for x in result if x["name"] not in drop]


LISTS = {"correct list": None, "no list": False, "old list": [], "wrong list": ["PBS-SAR-002", "PBS-SAR-010"]}


class ClientLookups(unittest.TestCase):
    def test_find_shows_the_exact_product_and_saves_nothing(self):
        for label, live in LISTS.items():
            for number, sku, status in [("1", "PBS-SAR-001", "LIVE"), ("2", "PBS-SAR-002", "NEW"), ("10", "PBS-SAR-010", "IN_PROGRESS")]:
                with self.subTest(label, sku=sku):
                    h = run("Register", tree(live=live), "Find a product", SAREE, "Finish", answers=[number])
                    self.assertEqual(details(h)["title"], sku)
                    self.assertIn("Status: " + status, details(h)["message"])
                    self.assertEqual((h.saves, h.moves), ([], []))

    def test_find_opens_the_cover_then_every_original(self):
        h = run("Register", tree(), "Find a product", SAREE, "Finish", answers=["1"])
        self.assertEqual([[p["data"] for p in group] for group in h.previews],
                         [["PBS-SAR-001 cover"], ["PBS-SAR-001 original 1", "PBS-SAR-001 original 2"]])

    def test_browse_lists_live_products_first_and_opens_the_chosen_one(self):
        h = run("Register", tree(), "Browse products", "All statuses", SAREE, "Finish", choose="PBS-SAR-002 · New")
        self.assertEqual(h.variables["browserChoices"], ["PBS-SAR-001 · Live", "PBS-SAR-0010 · Ready to publish",
                                                         "PBS-SAR-010 · In progress", "PBS-SAR-002 · New"])
        self.assertEqual(details(h)["title"], "PBS-SAR-002")

    def test_snapshots_open_their_own_file(self):
        for choice, name in [("Cover index snapshot", "visual-register.html"), ("Problems snapshot", "problems.json")]:
            files = tree()
            h = run("Register", files, choice)
            self.assertEqual(h.alerts, ["Snapshot not generated yet"])
            next(x for x in files if x["name"] == "views")["children"].append({"name": name, "data": {}})
            h = run("Register", files, choice)
            self.assertEqual(([[p["name"] for p in group] for group in h.previews], h.alerts), ([[name]], []))

    def test_corrections_are_saved_to_the_furthest_copy_even_with_an_old_list(self):
        """While a publication syncs, a phone can hold the LIVE row, the old READY row and the old list."""
        rows = [("PBS-SAR-001", "READY_TO_PUBLISH"), *ROWS]
        for label, live in LISTS.items():
            with self.subTest(label):
                h = run("Fix Product", tree(rows, live=live), SAREE, "Correct fabric / material", "Save material", answers=["1", "Silk"])
                written = [(path, json.loads(data)) for path, data in h.saves if path.startswith("register/") and "_replaced" not in path]
                self.assertEqual([path for path, _ in written], ["register/LIVE/pbs-sar-001.json"])
                self.assertEqual((written[0][1]["material"], written[0][1]["productStatus"]), ("Silk", "LIVE"))

    def test_stock_can_be_added_to_a_live_product_whatever_the_list_says(self):
        rows = [("PBS-SAR-001", "READY_TO_PUBLISH"), *ROWS]
        for label, live in LISTS.items():
            with self.subTest(label):
                h = run("Update Stock", tree(rows, live=live), SAREE, "Add stock to this SKU", answers=["1", "3"])
                request = json.loads(next(data for path, data in h.saves if path.startswith("stock-requests/PENDING/")))
                self.assertEqual((request["sku"], request["addQuantity"]), ("PBS-SAR-001", 3))

    def test_a_used_sku_is_refused_in_every_status_whatever_the_list_says(self):
        rows = [(f"PBS-SAR-{i:03d}", status) for i, status in enumerate(build.STATUSES, 1)]
        for label, live in {**LISTS, "list names a free SKU": ["PBS-SAR-009"]}.items():
            for number in range(1, 5):
                with self.subTest(label, number=number):
                    h = run("New Product", tree(rows, live=live), SAREE, answers=[str(number)], photos=PHOTO)
                    self.assertEqual((h.alerts, h.saves), (["This SKU has a current record"], []))
            h = run("New Product", tree(rows, live=live), SAREE, "Save this product and gallery", "Finish for now", answers=["9", "100", "250", "500", "Cotton", "2"], photos=PHOTO)
            self.assertEqual(h.saves[0][0], "register/NEW/pbs-sar-009.json")

    def test_nothing_is_saved_when_a_shared_folder_is_missing(self):
        flows = [("New Product", (SAREE,), ["9", "100", "250", "500", "Cotton", "2"]),
                 ("Update Stock", (SAREE, "OUT_OF_STOCK"), ["1"]),
                 *[("Fix Product", (SAREE, action), ["2", "120", "300"]) for action in
                   ("Manage product photos", "Correct fabric / material", "Correct weight", "Correct the prices",
                    "Wrong SKU: cancel this submission", "Finish legacy album linking")]]
        for missing in ("log", "gallery-history", "agent"):
            for flow, menus, answers in flows:
                with self.subTest(flow, menus=menus, missing=missing):
                    h = run(flow, tree(drop=[missing]), *menus, answers=answers, photos=PHOTO)
                    self.assertEqual((h.alerts, h.saves, h.moves), (["Operations folder is incomplete"], [], []))

    def test_work_does_not_grow_with_the_catalogue(self):
        def count(size, flow, *menus, **kwargs):
            rows = [(f"PBS-SAR-{i:03d}", build.STATUSES[i % 4]) for i in range(1, size + 1)]
            actions, original = [], test_photo_links.action_name
            test_photo_links.action_name = lambda a: actions.append(1) or original(a)
            try:
                h = run(flow, tree(rows), *menus, **kwargs)
            finally:
                test_photo_links.action_name = original
            self.assertNotIn("Product not found", h.alerts)
            return len(actions)
        for flow, menus, kwargs in [("Register", ("Find a product", SAREE, "Finish"), {"answers": ["3"]}),
                                    ("Register", ("Browse products", "All statuses", "All categories", "Finish"), {"choose": "PBS-SAR-003 · Live"}),
                                    ("Fix Product", (SAREE, "Manage product photos", "Cancel"), {"answers": ["4"]})]:
            with self.subTest(flow, menus=menus):
                small, large = count(8, flow, *menus, **kwargs), count(400, flow, *menus, **kwargs)
                self.assertEqual(small, large)
                self.assertLess(large, 400)

    def test_messages_do_not_name_operator_menus_that_no_longer_exist(self):
        for name, flow in FLOWS.items():
            for action in flow({"filename": "test"}).actions:
                if action["WFWorkflowActionIdentifier"].endswith(".alert"):
                    self.assertNotIn("Operator →", str(action["WFWorkflowActionParameters"]), name)


if __name__ == "__main__":
    unittest.main()
