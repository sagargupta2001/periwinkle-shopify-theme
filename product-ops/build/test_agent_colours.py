"""One Shopify product for several colour SKUs: grouping, publication checks and corrections, on temporary files."""
import json
import unittest

import test_agent_register as agent
from operations_config import CATEGORIES
from product_context import current_context, queue_context
from register_ops import Register, RegisterError
from test_agent_corrections import AgentCase

GROUP, OTHER_GROUP = "PBS-ACC-001-20261201100000", "PBS-ACC-009-20261202100000"
PRODUCT = "gid://shopify/Product/500"
RED, BLUE, GREEN = "PBS-ACC-001", "PBS-ACC-002", "PBS-ACC-003"
URL = "https://periwinklebysherry.com/products/cotton-pouch"


def variant(sku):
    return f"gid://shopify/ProductVariant/{int(sku[-3:])}"


class Colours(AgentCase):
    def add(self, sku, colour, group=GROUP, **fields):
        row = {**self.row, "sku": sku, "weightGrams": 100, "weightBasis": "item_only", "weightSource": "entered",
               "colour": colour, "colourGroup": group, **fields}
        self.write(f"products/{sku.lower()}.json", {"sku": sku, "submittedAt": row["submittedAt"]})
        self.write(f"register/NEW/{sku.lower()}.json", row)

    def sha(self, sku):
        return self.register.snapshot(sku)["sha256"]

    def list_colour(self, sku, product=PRODUCT):
        self.register.transition("start", sku, self.sha(sku))
        self.register.checkpoint(sku, self.sha(sku), {"productId": product, "variantId": variant(sku), "handle": "cotton-pouch"})
        self.register.transition("ready", sku, self.sha(sku), URL)

    def verified(self, sku, colours, **changes):
        several = len(colours) > 1
        value = {**self.receipt(), "sku": sku, "productId": PRODUCT, "url": URL, "weightGrams": 100, "weightUnit": "GRAMS",
                 "mediaCount": 2 * len(colours), "singleDefaultVariant": not several, "optionNames": ["Colour"] if several else ["Title"],
                 "featuredMediaId": "gid://shopify/MediaImage/1", "variantMediaId": f"gid://shopify/MediaImage/{int(sku[-3:])}",
                 "variants": [{"sku": s, "colour": c, "variantId": variant(s)} for s, c in colours.items()]}
        return {**value, **changes}

    def publish(self, sku, receipt):
        return self.register.transition("publish", sku, self.sha(sku), receipt=receipt)

    def test_every_category_has_a_valid_sku(self):
        for _, code in CATEGORIES:
            self.assertEqual(self.register.key(f"PBS-{code}-001"), f"pbs-{code.lower()}-001")
        with self.assertRaises(RegisterError):
            self.register.key("PBS-ACC-001-RED")

    def test_colours_find_each_other_and_ignore_other_items(self):
        self.add(RED, "Red"); self.add(BLUE, "Blue"); self.add("PBS-ACC-009", "Blue", OTHER_GROUP)
        self.assertEqual([o["sku"] for o in self.register.snapshot(RED)["otherColours"]], [BLUE])
        self.assertEqual(self.register.snapshot("PBS-ACC-009")["otherColours"], [])
        self.assertNotIn("otherColours", self.register.snapshot(self.sku))
        listed = {item["sku"]: item for item in queue_context(self.register)["eligible"]}
        self.assertEqual((listed[RED]["colour"], listed[RED]["otherColours"]), ("Red", ["PBS-ACC-002 Blue NEW"]))
        self.assertNotIn("colour", listed[self.sku])

    def test_several_colours_are_published_as_one_product(self):
        colours = {RED: "Red", BLUE: "Blue", GREEN: "Green"}
        for sku, colour in colours.items():
            self.add(sku, colour)
            self.list_colour(sku)
        for sku in colours:
            self.publish(sku, self.verified(sku, colours))
            row = self.register.snapshot(sku)["row"]
            self.assertEqual((row["productStatus"], row["shopifyUrl"], row["colour"], row["colourGroup"]), ("LIVE", URL, colours[sku], GROUP))

    def test_one_colour_is_an_ordinary_product_and_a_second_can_join_it_later(self):
        self.add(RED, "Red"); self.list_colour(RED)
        with self.assertRaisesRegex(RegisterError, "single default variant"):
            self.publish(RED, self.verified(RED, {RED: "Red"}, singleDefaultVariant=False))
        self.publish(RED, self.verified(RED, {RED: "Default Title"}))
        self.add(BLUE, "Blue"); self.list_colour(BLUE)
        self.publish(BLUE, self.verified(BLUE, {RED: "Red", BLUE: "Blue"}))
        self.assertEqual({self.register.snapshot(s)["row"]["productStatus"] for s in (RED, BLUE)}, {"LIVE"})

    def test_publication_refuses_a_wrong_or_lost_colour(self):
        colours = {RED: "Red", BLUE: "Blue"}
        for sku, colour in colours.items():
            self.add(sku, colour); self.list_colour(sku)
        good = self.verified(BLUE, colours)
        swapped = [{**v, "variantId": variant(RED if v["sku"] == BLUE else BLUE)} for v in good["variants"]]
        bad = {"lost colour": {"variants": good["variants"][1:]}, "unknown colour": {"variants": good["variants"] + [{"sku": GREEN, "colour": "Green", "variantId": variant(GREEN)}]},
               "wrong name": {"variants": [good["variants"][0], {**good["variants"][1], "colour": "Navy"}]},
               "sibling's wrong name": {"variants": [{**good["variants"][0], "colour": "Pink"}, good["variants"][1]]},
               "swapped variants": {"variants": swapped}, "missing": {"variants": None}, "empty": {"variants": []},
               "duplicate": {"variants": [good["variants"][1]] * 2}, "wrong option": {"optionNames": ["Color"]},
               "two options": {"optionNames": ["Colour", "Size"]}, "still default": {"singleDefaultVariant": True},
               "too few photos": {"mediaCount": 3}, "no colour photo": {"variantMediaId": None}, "no cover": {"featuredMediaId": None},
               "wrong price": {"price": "1"}}
        for label, change in bad.items():
            with self.subTest(label), self.assertRaises(RegisterError):
                self.publish(BLUE, {**good, **change})
        self.assertEqual(self.register.snapshot(BLUE)["row"]["productStatus"], "READY_TO_PUBLISH")
        self.publish(BLUE, good)

    def test_each_colour_shows_its_own_approved_photo(self):
        colours = {RED: "Red", BLUE: "Blue"}
        for sku, colour in colours.items():
            self.add(sku, colour); self.list_colour(sku)
        asset = self.root / "gallery-assets/pbs-acc-002/a.jpg"
        asset.parent.mkdir(parents=True); asset.write_bytes(b"photo")
        sha = agent.sys.modules["register_ops"].digest(b"photo")
        item = {"path": "gallery-assets/pbs-acc-002/a.jpg", "sha256": sha}
        (self.root / "galleries").mkdir(exist_ok=True)
        self.write("galleries/pbs-acc-002.json", {"sku": BLUE, "submittedAt": self.row["submittedAt"], "revision": "r1", "state": "complete",
                   "verification": "confirmed", "sources": [item], "generated": [item], "expectedCount": 1, "savedCount": 1,
                   "imageApproval": "approved", "approval": {}, "cover": {**item, "mediaId": "gid://shopify/MediaImage/2"}})
        self.register.checkpoint(BLUE, self.sha(BLUE), {"sourceGalleryRevision": "r1"})
        with self.assertRaisesRegex(RegisterError, "featured media"):
            self.publish(BLUE, self.verified(BLUE, colours, variantMediaId="gid://shopify/MediaImage/1"))
        self.publish(BLUE, self.verified(BLUE, colours))

    def test_shopify_ids_cannot_be_mixed_up_between_colours(self):
        for sku, colour in {RED: "Red", BLUE: "Blue"}.items():
            self.add(sku, colour)
            self.register.transition("start", sku, self.sha(sku))
        self.register.checkpoint(RED, self.sha(RED), {"productId": PRODUCT, "variantId": variant(RED)})
        with self.assertRaisesRegex(RegisterError, "different Shopify product"):
            self.register.checkpoint(BLUE, self.sha(BLUE), {"productId": "gid://shopify/Product/999"})
        with self.assertRaisesRegex(RegisterError, "already belongs"):
            self.register.checkpoint(BLUE, self.sha(BLUE), {"productId": PRODUCT, "variantId": variant(RED)})
        self.register.checkpoint(BLUE, self.sha(BLUE), {"productId": PRODUCT, "variantId": variant(BLUE)})

    def test_an_accessory_needs_a_weight(self):
        self.add(RED, "Red", weightGrams=None, weightBasis="", weightSource="unknown"); self.list_colour(RED)
        with self.assertRaisesRegex(RegisterError, "weight is required"):
            self.publish(RED, self.verified(RED, {RED: "Red"}))

    def test_colour_corrections_are_logged_and_refuse_duplicates(self):
        self.add(RED, "Red"); self.add(BLUE, "Blue")
        for wrong in ("red", "RED", "", 'Blue"', " Blue", "Re\nd"):
            with self.subTest(wrong), self.assertRaises(RegisterError):
                self.register.correct("correct-colour", BLUE, self.sha(BLUE), {"colour": wrong})
        result = json.loads(self.command("correct-colour", "--sku", BLUE, "--expected-sha256", self.sha(BLUE), "--colour", " Navy  Blue").stdout)
        self.assertEqual((result["row"]["colour"], result["row"]["colourGroup"], result["shopifyUpdateNeeded"]), ("Navy Blue", GROUP, False))
        event = next(e for e in self.events() if e["eventType"] == "COLOUR_CORRECTED")
        self.assertEqual((event["previousValue"], event["newValue"]), ("Blue", "Navy Blue"))
        with self.assertRaisesRegex(RegisterError, "saved with a colour"):
            self.register.correct("correct-colour", self.sku, self.sha(self.sku), {"colour": "Red"})

    def test_a_colour_saved_as_a_new_item_can_join_the_right_one(self):
        self.add(RED, "Red"); self.add("PBS-ACC-009", "Blue", OTHER_GROUP); self.add("PBS-ACC-010", "Red", "PBS-ACC-010-20261202100000")
        sku = "PBS-ACC-009"
        self.command("group-colours", "--sku", sku, "--expected-sha256", self.sha(sku), "--same-item-as", RED)
        self.assertEqual([o["sku"] for o in self.register.snapshot(RED)["otherColours"]], [sku])
        refused = self.command("group-colours", "--sku", "PBS-ACC-010", "--expected-sha256", self.sha("PBS-ACC-010"), "--same-item-as", RED, check=False)
        self.assertIn("already this item in Red", refused.stderr)
        self.add(GREEN, "Green", "PBS-ACC-003-20261202100000"); self.list_colour(GREEN, "gid://shopify/Product/7")
        with self.assertRaisesRegex(RegisterError, "already has a Shopify listing"):
            self.register.correct("group-colours", GREEN, self.sha(GREEN), {"colourGroup": GROUP})

    def test_an_interrupted_colour_correction_recovers_once(self):
        self.add(BLUE, "Blue")
        for phase in ("intent", "archive", "row", "log", "source_removed"):
            with self.subTest(phase):
                root, broken = self.interrupted_copy(phase)
                with self.assertRaises(RuntimeError):
                    broken.correct("correct-colour", BLUE, broken.snapshot(BLUE)["sha256"], {"colour": "Navy"})
                fixed = Register(root)
                fixed.recover(fixed.pending(BLUE)[0]["id"])
                self.assertEqual(fixed.snapshot(BLUE)["row"]["colour"], "Navy")

    def test_the_queue_reports_the_same_colour_twice_and_damaged_groups(self):
        self.add(RED, "Red"); self.add(BLUE, "red")
        self.assertTrue(any("same item in the same colour" in p for p in self.register.queue()["problems"]))
        self.add(BLUE, "Blue", "not-a-group")
        self.assertTrue(any("damaged" in p for p in self.register.queue()["problems"]))

    def test_stock_and_holds_name_the_exact_colour(self):
        colours = {RED: "Red", BLUE: "Blue"}
        for sku, colour in colours.items():
            self.add(sku, colour); self.list_colour(sku)
        for sku in colours:
            self.publish(sku, self.verified(sku, colours))
        request = "20261210100000-pbs-acc-002"
        self.write(f"stock-requests/PENDING/{request}.json", {"requestId": request, "sku": BLUE, "requestedStockStatus": "OUT_OF_STOCK",
                                                               "addQuantity": None, "requestStatus": "PENDING"})
        receipt = {"checkedAt": self.receipt()["checkedAt"], "sku": BLUE, "productId": PRODUCT, "tracked": True, "availableQuantity": 0}
        for wrong in ({}, {"variantId": variant(RED)}):
            with self.assertRaises(RegisterError):
                self.register.complete_stock(request, self.sha(BLUE), {**receipt, **wrong})
        self.register.complete_stock(request, self.sha(BLUE), {**receipt, "variantId": variant(BLUE)})
        self.assertEqual([self.register.snapshot(s)["row"]["stockStatus"] for s in colours], ["IN_STOCK", "OUT_OF_STOCK"])
        held = self.verified(RED, colours, status="DRAFT", onlineStorePublished=False, reason="Client asked")
        result = self.register.transition("hold", RED, self.sha(RED), receipt=held)
        self.assertEqual(result["otherColoursStillLive"], [BLUE])


if __name__ == "__main__":
    unittest.main()
