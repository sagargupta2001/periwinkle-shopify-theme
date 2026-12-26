"""Operator lookups: right product, no writes, and work that does not grow with the catalogue."""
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


def lookup_list(live, photos=(), version=1):
    names = lambda skus: "\n".join(sku.lower() for sku in skus)
    return {"name": "lookup.json", "data": {"version": version, "live": names(live), "photos": names(photos)}}


def with_list(tree, *args, **kwargs):
    next(x for x in tree if x["name"] == "views")["children"] = [lookup_list(*args, **kwargs)]
    return tree


def listed_folders(h_run):
    """Folders whose contents were listed during a run, as sets of the names inside."""
    listed, original = [], test_photo_links.action_name
    def watch(action):
        name = original(action)
        if name == "file.getfoldercontents":
            listed.append(action)
        return name
    test_photo_links.action_name = watch
    try:
        h = h_run()
    finally:
        test_photo_links.action_name = original
    return h, len(listed)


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

    def test_photos_open_cover_first_then_every_original_before_the_details(self):
        for number, expected in [("1", [["PBS-SAR-001 cover"], ["PBS-SAR-001 original 1", "PBS-SAR-001 original 2"]]),
                                 ("2", [["PBS-SAR-002 original 1", "PBS-SAR-002 original 2"]])]:
            h = run(catalogue(ROWS), FIND, "Saree (SAR)", "Finish", answers=[number])
            self.assertEqual([[p["data"] for p in (group if isinstance(group, list) else [group])] for group in h.previews], expected)
            self.assertIn("Photos: 2", details(h)["message"])
        h = run(catalogue(ROWS), PHOTOS, "Saree (SAR)", "View photos", answers=["1"])
        shown = [p["data"] for group in h.previews for p in (group if isinstance(group, list) else [group])]
        self.assertEqual(set(shown), {"PBS-SAR-001 cover", "PBS-SAR-001 original 1", "PBS-SAR-001 original 2"})
        self.assert_read_only(h)

    def test_a_broken_setup_stops_before_any_lookup(self):
        cases = [("Operations setup differs", catalogue(ROWS, settings={"rootId": "other"})),
                 ("Update this shortcut", catalogue(ROWS, settings={"minimumShortcutBuild": build.OPERATOR_BUILD + 1})),
                 ("Operations folder needs setup", catalogue(ROWS)[1:])]
        for alert, tree in cases:
            with self.subTest(alert=alert):
                h = run(tree, FIND, "Saree (SAR)", "Finish", answers=["1"])
                self.assertEqual(h.alerts, [alert])
                self.assertTrue(h.exited)

    def test_photos_cannot_be_changed_when_a_shared_folder_is_missing(self):
        for name in ("gallery-history", "log", "stock-requests"):
            with self.subTest(missing=name):
                tree = [x for x in catalogue(ROWS) if x["name"] != name]
                h = run(tree, PHOTOS, "Saree (SAR)", "Manage product photos", answers=["1"])
                self.assertEqual(h.alerts, ["Operations folder is incomplete"])
                self.assertTrue(h.exited)
                self.assert_read_only(h)

    def test_optional_photo_link_folder_is_only_opened_when_it_exists(self):
        self.assertEqual(details(run(catalogue(ROWS), FIND, "Saree (SAR)", "Finish", answers=["1"]))["title"], "PBS-SAR-001")
        extra = [folder("photo-links", [{"name": "pbs-min-900.json", "data": {}}]), folder("photo-pending")]
        self.assertEqual(details(run(catalogue(ROWS, extra=extra), FIND, "Saree (SAR)", "Finish", answers=["1"]))["title"], "PBS-SAR-001")
        unchecked = build.Store("Unchecked", {"filename": "test"}, build.BLUE, quick=True)
        with self.assertRaises(ValueError):
            build.quick_lookup.metadata_file(unchecked, "galleries", named("key"), "gallery")

    def test_listed_products_open_their_photo_record_without_listing_the_folder(self):
        for number, listed in [("1", False), ("2", True)]:
            opened, original = [], PreviewHarness.value
            def value(harness, item):
                result = original(harness, item)
                if result == "galleries":
                    opened.append(result)
                return result
            PreviewHarness.value = value
            try:
                h = run(catalogue(ROWS), FIND, "Saree (SAR)", "Finish", answers=[number])
            finally:
                PreviewHarness.value = original
            self.assertEqual(bool(opened), listed)
            self.assertIsNotNone(details(h))
        tree = catalogue(ROWS)  # Still opens if a listed product ever lacks the record.
        next(x for x in tree if x["name"] == "galleries")["children"] = []
        h = run(tree, FIND, "Saree (SAR)", "Finish", answers=["1"])
        self.assertEqual((details(h)["title"], h.previews), ("PBS-SAR-001", []))

    def test_speed_check_is_left_out_of_normal_builds(self):
        text = repr(build.operator_bundle({"filename": "test"}).actions)
        self.assertNotIn("speed", text.lower())

    def test_speed_check_copies_the_stages_without_writing(self):
        build.TIMED = True
        self.addCleanup(setattr, build, "TIMED", False)
        h = run(catalogue(ROWS), FIND, "Saree (SAR)", "Copy speed check", answers=["1"])
        stages = [action["WFWorkflowActionParameters"]["WFDateFormat"].split("'")[1]
                  for action in build.operator_bundle({"filename": "test"}).actions
                  if action_name(action) == "format.date" and "'" in action["WFWorkflowActionParameters"]["WFDateFormat"][8:]
                  and action["WFWorkflowActionParameters"]["WFDateFormat"].startswith("HH:")]
        self.assertTrue({"started", "setup checked", "number entered", "listed LIVE", "product found", "photo record",
                         "cover loaded", "cover closed", "source photos loaded"} <= set(stages))
        self.assertIsNotNone(h.clipboard)
        self.assert_read_only(h)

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


class QuickLookupsWithList(QuickLookups):
    """Every lookup above must give the same result when the agent helper's list exists."""
    def setUp(self):
        plain = globals()["catalogue"]
        def listed(rows, **kwargs):
            tree = plain(rows, **kwargs)
            live = [sku for sku, status in rows if status == "LIVE"]
            return with_list(tree, live, [sku for sku, _ in rows if sku not in live])
        globals()["catalogue"] = listed
        self.addCleanup(globals().__setitem__, "catalogue", plain)

    def test_listed_products_open_their_photo_record_without_listing_the_folder(self):
        for number, folders in [("1", 1), ("2", 4)]:  # LIVE: views only. NEW: views and the three earlier statuses.
            h, listed = listed_folders(lambda: run(catalogue(ROWS), FIND, "Saree (SAR)", "Finish", answers=[number]))
            self.assertIsNotNone(details(h))
            self.assertEqual((listed, len(h.previews) > 0), (folders, True))


class LookupList(unittest.TestCase):
    def find(self, tree, number):
        return run(tree, FIND, "Saree (SAR)", "Finish", answers=[number])

    def test_an_out_of_date_list_never_hides_or_misreports_a_product(self):
        cases = {"published since": ([], "1", "LIVE"), "moved back since": (["PBS-SAR-001", "PBS-SAR-010"], "10", "IN_PROGRESS"),
                 "never live": (["PBS-SAR-002"], "2", "NEW")}
        for label, (live, number, status) in cases.items():
            with self.subTest(label):
                h = self.find(with_list(catalogue(ROWS), live), number)
                self.assertIn("Status: " + status, details(h)["message"])
                self.assertTrue(h.previews)

    def test_a_product_the_list_names_but_nobody_has_is_not_found(self):
        h = self.find(with_list(catalogue(ROWS), ["PBS-SAR-099"]), "99")
        self.assertEqual(h.alerts, ["Product not found"])

    def test_an_unreadable_or_newer_list_is_ignored(self):
        for version in (2, ""):
            h = run(with_list(catalogue(ROWS), ["PBS-SAR-777"], version=version), BROWSE, "Live", "Saree (SAR)", "Finish",
                    choose="PBS-SAR-001 · Live")
            self.assertEqual(details(h)["title"], "PBS-SAR-001")

    def test_similar_numbers_are_not_confused(self):
        h = self.find(with_list(catalogue(ROWS), ["PBS-SAR-0010", "PBS-SAR-1000"]), "10")
        self.assertIn("Status: IN_PROGRESS", details(h)["message"])


if __name__ == "__main__":
    unittest.main()
