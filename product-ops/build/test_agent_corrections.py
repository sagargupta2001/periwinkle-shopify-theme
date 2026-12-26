"""Agent price/weight/material corrections, move-back and client stock requests, on temporary files."""
from datetime import datetime, timedelta, timezone
import json
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest

import test_agent_register as agent
from operations_config import BUILD, OPERATOR_BUILD, ROOT_ID, SCHEMA_VERSION
from register_ops import Register, RegisterError

KEY = "pbs-sar-001"


class Interrupted(RuntimeError):
    pass


class AgentCase(unittest.TestCase):
    write, move = agent.AgentRegister.write, agent.AgentRegister.move
    ready, receipt = agent.AgentRegister.ready, agent.AgentRegister.receipt

    def setUp(self):
        agent.AgentRegister.setUp(self)
        for name in ("COMPLETED", "REJECTED", "_handled"):
            (self.root / "stock-requests" / name).mkdir()
        (self.root / "stock-requests/PENDING/request.json").unlink()

    def live(self):
        self.ready()
        self.move("publish", receipt=self.receipt())

    def correct(self, action, values, **kwargs):
        return self.register.correct(action, self.sku, self.register.snapshot(self.sku)["sha256"], values, **kwargs)

    def events(self, root=None):
        return [json.loads(p.read_text()) for p in ((root or self.root) / "log").glob("*.json")]

    def files(self, root=None):
        root = root or self.root
        return {str(p.relative_to(root)): p.read_bytes() for p in root.rglob("*") if p.is_file()}

    def interrupted_copy(self, phase):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        root = Path(folder.name) / "copy"
        shutil.copytree(self.root, root)
        def fail(actual):
            if actual == phase:
                raise Interrupted(phase)
        return root, Register(root, fault=fail)

    def command(self, *arguments, check=True):
        return subprocess.run([sys.executable, str(agent.SKILL / "register_ops.py"), "--root", str(self.root), *arguments],
                              capture_output=True, text=True, check=check)


class LookupList(AgentCase):
    def setUp(self):
        super().setUp()
        for name in ("views", "galleries"):
            (self.root / name).mkdir(exist_ok=True)
        self.path = self.root / "views/lookup.json"

    def saved(self):
        value = json.loads(self.path.read_text())
        self.assertEqual(value["version"], 1)
        return value["live"].split(), value["photos"].split()

    def test_the_list_follows_every_move_into_and_out_of_live(self):
        (self.root / f"galleries/{KEY}.json").write_text("{}")
        self.command("refresh-lookup")
        self.assertEqual(self.saved(), ([], [KEY]))
        (self.root / f"galleries/{KEY}.json").unlink()
        self.live()
        self.assertEqual(self.saved(), ([KEY], []))
        self.move("hold", receipt=self.receipt(status="DRAFT", onlineStorePublished=False, reason="Fix listing"))
        self.assertEqual(self.saved(), ([], []))

    def test_only_record_files_are_listed_and_unchanged_lists_are_not_rewritten(self):
        for name in ("_keep.txt", ".DS_Store", "pbs-sar-009 2.json", "pbs-sar-009.json.icloud"):
            (self.root / "register/LIVE" / name).write_text("{}")
        self.command("refresh-lookup")
        self.assertEqual(self.saved(), ([], []))
        before = self.path.stat().st_ino
        self.command("refresh-lookup")
        self.assertEqual(self.path.stat().st_ino, before)

    def test_a_failed_refresh_never_fails_the_change_itself(self):
        def broken():
            raise OSError("disk full")
        self.register.refresh_lookup = broken
        self.assertTrue(self.correct("correct-price", {"costPrice": 120, "sellingPrice": 300}, reason="Client review")["changed"])

    def test_a_staged_copy_gets_no_list(self):
        settings = {"schemaVersion": SCHEMA_VERSION, "rootId": ROOT_ID, "mode": "staging"}
        (self.root / "settings.json").write_text(json.dumps(settings))
        with self.register.lock(staged_gallery_preparation=True):
            pass
        self.assertFalse(self.path.exists())


class Corrections(AgentCase):
    def test_new_rows_are_corrected_without_claiming_the_product_for_the_agent(self):
        submission = (self.root / f"products/{KEY}.json").read_bytes()
        result = self.correct("correct-price", {"costPrice": 120, "sellingPrice": 300}, reason="Client review")
        self.assertTrue(result["changed"])
        self.assertFalse(result["shopifyUpdateNeeded"])
        self.assertEqual(self.register.snapshot(self.sku)["row"], {**self.row, "costPrice": 120, "sellingPrice": 300})
        self.assertFalse((self.root / f"agent/jobs/{KEY}.json").exists())
        self.assertEqual((self.root / f"products/{KEY}.json").read_bytes(), submission)
        event, = self.events()
        self.assertEqual((event["eventType"], event["previousValue"], event["newValue"], event["source"], event["writerBuild"]),
                         ("PRICE_CORRECTED", "cost 100 selling 250", "cost 120 selling 300", "operator", OPERATOR_BUILD))
        self.assertIn("Client review", event["notes"])
        archived, = (self.root / "register/_replaced").glob("*/*.json")
        self.assertEqual(json.loads(archived.read_text()), self.row)

    def test_live_corrections_change_only_their_fields_and_say_shopify_needs_the_same(self):
        self.live()
        before = self.register.snapshot(self.sku)
        for action, values in [("correct-price", {"costPrice": 100, "sellingPrice": 275}),
                               ("correct-weight", {"weightGrams": 640, "weightBasis": "item_only", "weightSource": "entered"}),
                               ("correct-material", {"material": 'Silk "cotton" blend'})]:
            row = self.register.snapshot(self.sku)["row"]
            result = self.correct(action, values)
            self.assertTrue(result["shopifyUpdateNeeded"])
            self.assertEqual(self.register.snapshot(self.sku)["row"], {**row, **values})
        after = self.register.snapshot(self.sku)
        self.assertEqual(after["job"], before["job"])
        self.assertEqual(after["row"]["productStatus"], "LIVE")
        self.assertEqual(after["row"]["publishedAt"], before["row"]["publishedAt"])

    def test_clearing_material_or_weight_works_and_repeating_a_correction_is_a_noop(self):
        self.correct("correct-material", {"material": "Cotton"})
        self.correct("correct-material", {"material": ""})
        self.assertFalse(self.correct("correct-material", {"material": ""})["changed"])
        self.assertEqual(self.register.snapshot(self.sku)["row"]["material"], "")
        self.assertEqual(len(self.events()), 2)

    def test_stale_or_foreign_fields_are_refused_without_writes(self):
        snapshot = self.register.snapshot(self.sku)
        self.write(f"register/NEW/{KEY}.json", {**self.row, "stockStatus": "OUT_OF_STOCK"})
        before = self.files()
        with self.assertRaisesRegex(RegisterError, "changed"):
            self.register.correct("correct-material", self.sku, snapshot["sha256"], {"material": "Silk"})
        for action, values in [("correct-price", {"sellingPrice": 1}), ("correct-material", {"material": "x", "shopifyUrl": "y"}),
                               ("complete-stock", {"stockStatus": "IN_STOCK", "lastStockUpdateAt": ""})]:
            with self.assertRaisesRegex(RegisterError, "Unsupported"):
                self.correct(action, values)
        self.assertEqual({k: v for k, v in self.files().items() if not k.startswith("agent/")},
                         {k: v for k, v in before.items() if not k.startswith("agent/")})

    def test_each_interruption_recovers_to_one_corrected_row_one_event_and_one_archive(self):
        for phase in ["intent", "archive", "row", "log", "source_removed"]:
            with self.subTest(phase=phase):
                root, broken = self.interrupted_copy(phase)
                with self.assertRaises(Interrupted):
                    broken.correct("correct-price", self.sku, broken.snapshot(self.sku)["sha256"], {"costPrice": 100, "sellingPrice": 260})
                recovery = Register(root)
                transaction, = recovery.pending(self.sku)
                with self.assertRaisesRegex(RegisterError, "Recover"):
                    recovery.correct("correct-material", self.sku, recovery.snapshot(self.sku)["sha256"], {"material": "Silk"})
                recovery.recover(transaction["id"])
                self.assertFalse(recovery.recover(transaction["id"])["changed"])
                self.assertEqual(recovery.snapshot(self.sku)["row"], {**self.row, "sellingPrice": 260})
                self.assertEqual(len(self.events(root)), 1)
                self.assertEqual(len(list((root / "register/_replaced").glob("*/*.json"))), 1)

    def test_an_edited_journal_cannot_change_other_fields(self):
        root, broken = self.interrupted_copy("intent")
        with self.assertRaises(Interrupted):
            broken.correct("correct-material", self.sku, broken.snapshot(self.sku)["sha256"], {"material": "Silk"})
        path, = (root / "agent/transactions").glob("*.json")
        intent = json.loads(path.read_text())
        intent["after"]["sellingPrice"] = 1
        path.write_text(json.dumps(intent))
        with self.assertRaisesRegex(RegisterError, "Invalid transaction"):
            Register(root).recover(intent["id"])
        self.assertEqual(Register(root).snapshot(self.sku)["row"], self.row)

    def test_command_line_reads_prices_weight_and_material_as_the_user_gives_them(self):
        def run(*arguments):
            sha = self.register.snapshot(self.sku)["sha256"]
            return json.loads(self.command(*arguments, "--sku", self.sku, "--expected-sha256", sha).stdout)["row"]
        self.assertEqual(run("correct-price", "--selling", "275.50")["sellingPrice"], 275.5)
        self.assertEqual(run("correct-price", "--cost", "90")["costPrice"], 90)
        self.assertEqual(run("correct-weight", "--weight", "0.5kg")["weightGrams"], 500)
        self.assertIsNone(run("correct-weight", "--weight", "unknown")["weightGrams"])
        self.assertEqual(run("correct-material", "--material", "  Silk\n blend ")["material"], "Silk blend")
        sha = self.register.snapshot(self.sku)["sha256"]
        base = ("--sku", self.sku, "--expected-sha256", sha)
        for arguments, message in [(("correct-price", "--selling", "50"), "allow-below-cost"), (("correct-price",), "required"),
                                   (("correct-price", "--selling", "1.234"), "two decimal"), (("correct-weight", "--weight", ""), None),
                                   (("correct-weight", "--weight", "heavy"), "g or kg"), (("correct-material",), "required")]:
            with self.subTest(arguments=arguments):
                result = self.command(*arguments, *base, check=False)
                self.assertNotEqual(result.returncode, 0)
                if message:
                    self.assertIn(message, result.stderr)
        self.assertEqual(self.register.snapshot(self.sku)["sha256"], sha)
        self.command("correct-price", "--selling", "50", "--allow-below-cost", *base)
        self.assertEqual(self.register.snapshot(self.sku)["row"]["sellingPrice"], 50)


class MoveBack(AgentCase):
    def test_ready_product_returns_to_in_progress_keeps_its_link_and_can_be_made_ready_again(self):
        self.ready()
        with self.assertRaisesRegex(RegisterError, "reason"):
            self.move("move-back")
        self.move("move-back", reason="Fix the title")
        snapshot = self.register.snapshot(self.sku)
        self.assertEqual((snapshot["row"]["productStatus"], snapshot["row"]["shopifyUrl"]), ("IN_PROGRESS", self.url))
        event = next(e for e in self.events() if e["eventType"] == "STATUS_MOVED_BACK")
        self.assertEqual((event["previousValue"], event["newValue"]), ("READY_TO_PUBLISH", "IN_PROGRESS"))
        self.assertIn("Fix the title", event["notes"])
        self.assertFalse(self.move("move-back", reason="again")["changed"])
        self.assertEqual([p["row"]["sku"] for p in self.register.queue()["products"]], [self.sku])
        self.move("ready", url=self.url)
        self.move("publish", receipt=self.receipt())
        with self.assertRaises(RegisterError):  # A LIVE product needs `hold` and Shopify proof.
            self.move("move-back", reason="no")


class Leftovers(AgentCase):
    def test_restored_old_copy_is_cleared_without_touching_the_live_row(self):
        self.ready()
        old = (self.root / f"register/READY_TO_PUBLISH/{KEY}.json").read_bytes()
        self.move("publish", receipt=self.receipt())
        self.assertFalse(self.register.archive_leftover(self.sku)["changed"])
        live, before = self.register.snapshot(self.sku), self.files()
        leftover = self.root / f"register/READY_TO_PUBLISH/{KEY}.json"
        for phase in ["archive", "log", None]:
            leftover.write_bytes(old)
            with self.assertRaises(RegisterError):
                self.register.snapshot(self.sku)
            if phase:
                def fail(actual):
                    if actual == phase:
                        raise Interrupted(phase)
                with self.assertRaises(Interrupted):
                    Register(self.root, fault=fail).archive_leftover(self.sku)
                self.assertTrue(leftover.exists())
            self.assertEqual(self.register.archive_leftover(self.sku)["archived"], ["READY_TO_PUBLISH"])
            self.assertEqual(self.register.snapshot(self.sku), live)
        after = self.files()
        self.assertEqual({k: v for k, v in after.items() if not k.startswith("log/")},
                         {k: v for k, v in before.items() if not k.startswith("log/")})
        self.assertIn("LEFTOVER_ROW_ARCHIVED", {e["eventType"] for e in self.events()})

    def test_the_latest_transaction_decides_even_when_the_old_copy_is_further_along(self):
        self.ready()
        old = (self.root / f"register/READY_TO_PUBLISH/{KEY}.json").read_bytes()
        self.move("move-back", reason="Fix the title")
        (self.root / f"register/READY_TO_PUBLISH/{KEY}.json").write_bytes(old)
        self.assertEqual(self.register.archive_leftover(self.sku)["row"]["productStatus"], "IN_PROGRESS")

    def test_a_copy_with_any_difference_or_no_history_is_left_for_review(self):
        self.write(f"register/IN_PROGRESS/{KEY}.json", {**self.row, "productStatus": "IN_PROGRESS"})
        with self.assertRaisesRegex(RegisterError, "No completed transaction"):
            self.register.archive_leftover(self.sku)
        (self.root / f"register/IN_PROGRESS/{KEY}.json").unlink()
        self.live()
        row = {**self.register.snapshot(self.sku)["row"], "productStatus": "READY_TO_PUBLISH", "sellingPrice": 999}
        self.write(f"register/READY_TO_PUBLISH/{KEY}.json", row)
        before = self.files()
        result = self.command("archive-leftover", "--sku", self.sku, check=False)
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("differs", result.stderr)
        self.assertEqual({k: v for k, v in self.files().items() if not k.startswith("agent/")},
                         {k: v for k, v in before.items() if not k.startswith("agent/")})


class StockRequests(AgentCase):
    def request(self, stamp="20261226100000", sku="PBS-SAR-001", wanted="OUT_OF_STOCK", quantity=None, **extra):
        request_id = f"{stamp}-{sku.lower()}"
        self.write(f"stock-requests/PENDING/{request_id}.json",
                   {"requestId": request_id, "sku": sku, "requestedStockStatus": wanted, "addQuantity": quantity,
                    "requestStatus": "PENDING", "requestedAt": "2026-12-26T10:00:00+05:30", "processedAt": "", "operatorNotes": "", **extra})
        return request_id

    def stock(self, **overrides):
        return {"sku": self.sku, "productId": "gid://shopify/Product/123", "checkedAt": datetime.now(timezone.utc).isoformat(),
                "tracked": True, "availableQuantity": 0, **overrides}

    def complete(self, request_id, receipt=None, register=None):
        register = register or self.register
        return register.complete_stock(request_id, register.snapshot(self.sku)["sha256"], receipt)

    def test_completing_out_of_stock_updates_row_outcome_history_and_archive_once(self):
        self.live()
        request_id = self.request()
        original = (self.root / f"stock-requests/PENDING/{request_id}.json").read_bytes()
        row, job = self.register.snapshot(self.sku)["row"], self.register.snapshot(self.sku)["job"]
        self.complete(request_id, self.stock())
        after = self.register.snapshot(self.sku)
        self.assertEqual(after["row"], {**row, "stockStatus": "OUT_OF_STOCK", "lastStockUpdateAt": after["row"]["lastStockUpdateAt"]})
        self.assertTrue(after["row"]["lastStockUpdateAt"])
        self.assertEqual(after["job"], job)
        closed = json.loads((self.root / f"stock-requests/COMPLETED/{request_id}.json").read_text())
        self.assertEqual((closed["requestStatus"], closed["requestedAt"]), ("COMPLETED", "2026-12-26T10:00:00+05:30"))
        self.assertTrue(closed["processedAt"])
        self.assertFalse((self.root / f"stock-requests/PENDING/{request_id}.json").exists())
        handled, = (self.root / "stock-requests/_handled").glob("*/*.json")
        self.assertEqual(handled.read_bytes(), original)
        event = next(e for e in self.events() if e["eventType"] == "STOCK_REQUEST_COMPLETED")
        self.assertEqual((event["previousValue"], event["newValue"]), ("IN_STOCK", "OUT_OF_STOCK"))
        count = len(self.events())
        self.assertFalse(self.complete(request_id, self.stock())["changed"])
        self.assertEqual(len(self.events()), count)

    def test_added_stock_needs_the_exact_shopify_change_and_keeps_initial_quantity(self):
        self.row["initialQuantity"] = 2
        self.write(f"register/NEW/{KEY}.json", self.row)
        self.ready()
        self.move("publish", receipt=self.receipt(availableQuantity=2))
        request_id = self.request(wanted="IN_STOCK", quantity=3)
        for bad in [self.stock(availableQuantity=5), self.stock(availableQuantity=6, quantityBefore=2),
                    self.stock(availableQuantity=3, quantityBefore=2)]:
            with self.assertRaisesRegex(RegisterError, "stock verification"):
                self.complete(request_id, bad)
        self.complete(request_id, self.stock(availableQuantity=5, quantityBefore=2))
        self.assertEqual(self.register.snapshot(self.sku)["row"]["initialQuantity"], 2)
        self.assertEqual(json.loads((self.root / f"stock-requests/COMPLETED/{request_id}.json").read_text())["addQuantity"], 3)

    def test_listed_products_need_fresh_matching_shopify_proof(self):
        self.live()
        request_id = self.request()
        old = (datetime.now(timezone.utc) - timedelta(hours=1)).isoformat()
        for bad in [None, {}, self.stock(availableQuantity=1), self.stock(tracked=False), self.stock(checkedAt=old),
                    self.stock(productId="gid://shopify/Product/9"), self.stock(sku="PBS-SAR-002")]:
            with self.subTest(receipt=bad), self.assertRaises(RegisterError):
                self.complete(request_id, bad)
        self.assertEqual(self.register.snapshot(self.sku)["row"]["stockStatus"], "IN_STOCK")
        self.assertTrue((self.root / f"stock-requests/PENDING/{request_id}.json").exists())

    def test_unlisted_product_needs_no_receipt_but_cannot_receive_added_stock(self):
        request_id = self.request(wanted="IN_STOCK", quantity=2)
        with self.assertRaisesRegex(RegisterError, "LIVE"):
            self.complete(request_id)
        self.register.reject_stock(request_id, "Not listed yet")
        second = self.request(stamp="20261226110000")
        self.complete(second)
        self.assertEqual(self.register.snapshot(self.sku)["row"]["stockStatus"], "OUT_OF_STOCK")
        self.assertFalse((self.root / f"agent/jobs/{KEY}.json").exists())

    def test_older_request_malformed_request_and_conflict_copy_are_stopped(self):
        older, newer = self.request(stamp="20261225100000"), self.request()
        with self.assertRaisesRegex(RegisterError, "older request first"):
            self.complete(newer)
        self.complete(older)
        self.complete(newer)
        for changes in [{"sku": "PBS-SAR-002"}, {"requestedStockStatus": "MAYBE"}, {"addQuantity": 2}, {"requestStatus": "COMPLETED"},
                        {"requestedStockStatus": "IN_STOCK", "addQuantity": "2"}]:
            with self.subTest(changes=changes):
                request_id = self.request(stamp="20261227100000")
                path = self.root / f"stock-requests/PENDING/{request_id}.json"
                path.write_text(json.dumps({**json.loads(path.read_text()), **changes}))
                with self.assertRaisesRegex(RegisterError, "malformed"):
                    self.complete(request_id)
                path.unlink()
        request_id = self.request(stamp="20261228100000")
        self.write(f"stock-requests/PENDING/{request_id} 2.json", {})
        with self.assertRaisesRegex(RegisterError, "conflict"):
            self.complete(request_id)
        for bad in ["../settings", "20261228100000-pbs-sar-001/../x", "request"]:
            with self.assertRaisesRegex(RegisterError, "Invalid stock request ID"):
                self.register.reject_stock(bad, "no")

    def test_rejecting_keeps_the_product_and_works_when_its_row_is_gone(self):
        request_id = self.request()
        row = self.register.snapshot(self.sku)
        with self.assertRaisesRegex(RegisterError, "reason"):
            self.register.reject_stock(request_id, " ")
        self.register.reject_stock(request_id, "Client changed their mind")
        self.assertEqual(self.register.snapshot(self.sku), row)
        missing = self.request(sku="PBS-SAR-999")
        self.register.reject_stock(missing, "No current product row")
        closed = json.loads((self.root / f"stock-requests/REJECTED/{missing}.json").read_text())
        self.assertEqual((closed["requestStatus"], closed["operatorNotes"]), ("REJECTED", "No current product row"))
        self.assertEqual([p.name for p in (self.root / "stock-requests/PENDING").iterdir()], [])
        self.assertEqual({e["eventType"] for e in self.events()}, {"STOCK_REQUEST_REJECTED"})
        self.assertFalse(self.register.reject_stock(missing, "again")["changed"])

    def test_every_interruption_recovers_to_one_outcome(self):
        self.live()
        request_id = self.request()
        logged = len(self.events())
        for outcome, phases in [("COMPLETED", ["intent", "archive", "row", "log", "source_removed", "request_closed"]),
                                ("REJECTED", ["intent", "log", "request_closed"])]:
            for phase in phases:
                with self.subTest(outcome=outcome, phase=phase):
                    root, broken = self.interrupted_copy(phase)
                    act = ((lambda r: self.complete(request_id, self.stock(), r)) if outcome == "COMPLETED"
                           else (lambda r: r.reject_stock(request_id, "Not needed")))
                    with self.assertRaises(Interrupted):
                        act(broken)
                    recovery = Register(root)
                    transaction, = recovery.pending(self.sku)
                    with self.assertRaisesRegex(RegisterError, "Recover"):
                        act(recovery)
                    recovery.recover(transaction["id"])
                    self.assertFalse(recovery.recover(transaction["id"])["changed"])
                    self.assertFalse(act(recovery)["changed"])
                    self.assertEqual(recovery.pending(), [])
                    self.assertEqual(len(self.events(root)), logged + 1)
                    self.assertEqual(list((root / "stock-requests/PENDING").iterdir()), [])
                    self.assertTrue((root / f"stock-requests/{outcome}/{request_id}.json").exists())
                    self.assertEqual(len(list((root / "stock-requests/_handled").glob("*/*.json"))), 1)
                    self.assertEqual(recovery.snapshot(self.sku)["row"]["stockStatus"],
                                     "OUT_OF_STOCK" if outcome == "COMPLETED" else "IN_STOCK")

    def test_queue_is_oldest_first_read_only_and_explains_problems(self):
        self.live()
        later = self.request(stamp="20261226120000", wanted="IN_STOCK", quantity=1)
        missing = self.request(stamp="20261225120000", sku="PBS-SAR-999")
        before = self.files()
        queue = json.loads(self.command("stock-queue").stdout)
        self.assertEqual(self.files(), before)
        self.assertEqual([q["requestId"] for q in queue], [missing, later])
        self.assertIn("one current row", queue[0]["problem"])
        self.assertEqual((queue[1]["productId"], queue[1]["addQuantity"], queue[1]["productStatus"]),
                         ("gid://shopify/Product/123", 1, "LIVE"))
        self.assertEqual(queue[1]["rowSha256"], self.register.snapshot(self.sku)["sha256"])

    def test_completing_from_the_command_line(self):
        self.live()
        request_id = self.request()
        receipt = self.root.parent / (self.root.name + "-receipt.json")
        self.addCleanup(receipt.unlink)
        receipt.write_text(json.dumps(self.stock()))
        queue = json.loads(self.command("stock-queue").stdout)
        self.command("complete-stock", "--request-id", request_id, "--expected-sha256", queue[0]["rowSha256"], "--receipt", str(receipt))
        self.assertEqual(json.loads(self.command("stock-queue").stdout), [])
        self.assertEqual(self.register.snapshot(self.sku)["row"]["stockStatus"], "OUT_OF_STOCK")


class Builds(unittest.TestCase):
    def test_agent_writes_the_operator_build_while_client_releases_keep_theirs(self):
        self.assertEqual((BUILD, OPERATOR_BUILD), (28, 32))


if __name__ == "__main__":
    unittest.main()
