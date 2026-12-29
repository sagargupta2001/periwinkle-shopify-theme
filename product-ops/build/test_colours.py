"""Items in several colours: one SKU each, joined by colourGroup, and no change for other products."""
import json
import unittest

import build
import colours
from test_client_lookups import FLOWS, PHOTO, SAREE, tree
from test_photo_links import PreviewHarness
from test_quick_lookup import FIND, details, run as operator_run

ACCESSORY = "Accessory (ACC)"
SAVE, FINISH = "Save this product and gallery", "Finish for now"
YES = "Yes, add another colour"
GROUP = "PBS-ACC-001-20261201100000"


def run(flow, files, *menus, answers=(), photos=PHOTO):
    h = PreviewHarness(files, {"answers": list(answers), "photoSelections": [list(photos)]}, menu_choices=list(menus))
    h.run(FLOWS[flow]({"filename": "test"}))
    return h


def saved(h, path):
    found = [json.loads(data) for target, data in h.saves if target == path]
    return found[-1] if found else None


def with_colours(rows, live=None, **fields):
    """rows: (sku, status, colour)"""
    files = tree([(sku, status) for sku, status, _ in rows], live=live)
    colour_of = {sku: colour for sku, _, colour in rows}
    for status in next(x for x in files if x["name"] == "register")["children"]:
        for file in status["children"]:
            colour = colour_of.get(file["data"].get("sku"))
            if colour:
                file["data"].update(colour=colour, colourGroup=GROUP, **fields)
    return files


RED = [("PBS-ACC-001", "NEW", "Red")]
NEW_BLUE = (ACCESSORY, colours.ANOTHER, YES, colours.SAME, SAVE, FINISH)


class Colours(unittest.TestCase):
    def test_first_colour_starts_its_own_group(self):
        h = run("New Product", tree(), ACCESSORY, colours.NEW_ITEM, SAVE, FINISH, answers=["1", " Navy Blue ", "300", "650", "100", "Cotton", "4"])
        row = saved(h, "register/NEW/pbs-acc-001.json")
        self.assertEqual((row["sku"], row["colour"], row["colourGroup"]), ("PBS-ACC-001", "Navy Blue", "PBS-ACC-001-20261208160000"))
        self.assertRegex(row["colourGroup"], colours.GROUP_RULE)
        self.assertEqual((row["costPrice"], row["sellingPrice"], row["weightGrams"], row["material"], row["initialQuantity"]), (300, 650, 100, "Cotton", 4))
        submission = saved(h, "products/pbs-acc-001.json")
        self.assertEqual((submission["colour"], submission["colourGroup"]), (row["colour"], row["colourGroup"]))
        self.assertIn("Colour: Navy Blue", h.menu_prompts[-2])
        self.assertIn("Colour: Navy Blue", h.clipboard)

    def test_another_colour_copies_the_details_and_joins_the_group(self):
        for status in build.STATUSES:
            for live in (None, False, []):
                with self.subTest(status=status, live=live):
                    h = run("New Product", with_colours([("PBS-ACC-001", status, "Red")], live=live), *NEW_BLUE, answers=["1", "2", "Blue", "6"])
                    row = saved(h, "register/NEW/pbs-acc-002.json")
                    self.assertEqual((row["sku"], row["colour"], row["colourGroup"], row["initialQuantity"]), ("PBS-ACC-002", "Blue", GROUP, 6))
                    self.assertEqual((row["costPrice"], row["sellingPrice"], row["weightGrams"], row["weightSource"], row["material"]),
                                     (100, 200, 500, "entered", "Cotton"))
                    self.assertIsNone(saved(h, f"register/{status}/pbs-acc-001.json"))  # The first colour is not touched.
                    self.assertIn("Another colour of: PBS-ACC-001 (Red)", h.menu_prompts[-2])

    def test_any_colour_of_the_item_can_be_chosen(self):
        files = with_colours([("PBS-ACC-001", "LIVE", "Red"), ("PBS-ACC-002", "NEW", "Blue")])
        h = run("New Product", files, *NEW_BLUE, answers=["2", "3", "Green", "1"])
        self.assertEqual(saved(h, "register/NEW/pbs-acc-003.json")["colourGroup"], GROUP)

    def test_numbering_still_reads_every_used_number(self):
        files = with_colours(RED)
        next(x for x in files if x["name"] == "products")["children"].append({"name": "pbs-acc-001.json", "data": {}})
        h = run("New Product", files, *NEW_BLUE, answers=["1", "2", "Blue", "1"])
        self.assertIn(["001"], h.variables["numbers"])

    def test_different_details_can_be_entered_for_one_colour(self):
        h = run("New Product", with_colours(RED), ACCESSORY, colours.ANOTHER, YES, colours.CHANGE, SAVE, FINISH,
                answers=["1", "2", "Blue", "350", "700", "120", "Silk", "1"])
        row = saved(h, "register/NEW/pbs-acc-002.json")
        self.assertEqual((row["costPrice"], row["sellingPrice"], row["weightGrams"], row["material"], row["colourGroup"]), (350, 700, 120, "Silk", GROUP))

    def test_unknown_weight_is_copied_as_unknown(self):
        h = run("New Product", with_colours(RED, weightGrams=None, weightBasis="", weightSource="unknown", material=""), *NEW_BLUE, answers=["1", "2", "Blue", "1"])
        row = saved(h, "register/NEW/pbs-acc-002.json")
        self.assertEqual((row["weightGrams"], row["weightBasis"], row["weightSource"], row["material"]), (None, "", "unknown", ""))

    def test_nothing_is_saved_when_the_colour_or_item_is_wrong(self):
        cases = [("Colour already saved", with_colours(RED), NEW_BLUE, ["1", "2", "red"]),
                 ("Item not found", with_colours(RED), NEW_BLUE, ["9"]),
                 ("No colour recorded", tree([("PBS-ACC-001", "NEW")]), NEW_BLUE, ["1"]),
                 *[("Please check the colour", tree(), (ACCESSORY, colours.NEW_ITEM), ["1", colour])
                   for colour in ("", "  ", '12"', "Red\\", "x" * 41, "लाल")]]
        for title, files, menus, answers in cases:
            with self.subTest(title, answers=answers):
                h = run("New Product", files, *menus, answers=answers)
                self.assertEqual((h.alerts, h.saves, h.exited), ([title], [], True))
        h = run("New Product", with_colours(RED), ACCESSORY, colours.ANOTHER, "No, stop", answers=["1"])
        self.assertEqual((h.saves, h.exited), ([], True))

    def test_every_correction_keeps_the_colour_and_group(self):
        for action, answers, extra in [("Correct fabric / material", ["1", "Silk"], ["Save material"]), ("Correct weight", ["1", "90"], []),
                                       ("Correct the prices", ["1", "310", "660"], [])]:
            with self.subTest(action):
                row = saved(run("Fix Product", with_colours(RED), ACCESSORY, action, *extra, answers=answers), "register/NEW/pbs-acc-001.json")
                self.assertEqual((row["colour"], row["colourGroup"]), ("Red", GROUP))

    def test_the_colour_can_be_corrected_before_listing_starts(self):
        h = run("Fix Product", with_colours(RED), ACCESSORY, "Correct the colour", answers=["1", "Maroon"])
        row = saved(h, "register/NEW/pbs-acc-001.json")
        self.assertEqual((row["colour"], row["colourGroup"], h.alerts), ("Maroon", GROUP, ["Colour corrected"]))
        self.assertEqual(saved(h, "log/20261208160000-pbs-acc-001-colour-corrected.json")["previousValue"], "Red")
        h = run("Fix Product", with_colours([("PBS-ACC-001", "LIVE", "Red")]), ACCESSORY, "Correct the colour", answers=["1", "Maroon"])
        self.assertEqual((h.alerts, h.saves), (["Already being listed"], []))

    def test_other_categories_see_no_colour_step_or_field(self):
        h = run("New Product", tree(), SAREE, SAVE, FINISH, answers=["9", "100", "250", "500", "Cotton", "2"])
        row = saved(h, "register/NEW/pbs-sar-009.json")
        self.assertNotIn("colour", row)
        self.assertNotIn("colourGroup", saved(h, "products/pbs-sar-009.json"))
        self.assertNotIn("olour", "".join(h.menu_prompts))
        h = run("Fix Product", tree(), SAREE, "Leave it as it is", answers=["1"])
        self.assertNotIn("olour", "".join(h.menu_prompts))
        with self.assertRaises(AssertionError):  # The choice is not on the menu.
            run("Fix Product", tree(), SAREE, "Correct the colour", answers=["1"])

    def test_both_shortcuts_find_accessories_and_show_the_colour(self):
        files = with_colours([("PBS-ACC-001", "LIVE", "Red")])
        for h in (run("Register", files, "Find a product", ACCESSORY, "Finish", answers=["1"]),
                  operator_run(files, FIND, ACCESSORY, "Finish", answers=["1"])):
            self.assertIn("Colour: Red", details(h)["message"])
            self.assertEqual(h.saves, [])
        self.assertNotIn("Colour", details(run("Register", tree(), "Find a product", SAREE, "Finish", answers=["1"]))["message"])


if __name__ == "__main__":
    unittest.main()
