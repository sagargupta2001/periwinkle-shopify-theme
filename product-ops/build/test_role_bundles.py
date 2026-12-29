"""Prove packaging preserves each operation without installed helper shortcuts."""
import hashlib
import json
import re
import unittest

import build
from test_build import action_name

RELEASED = {"Client": (34, 5112, "73bce4e77305fb0fb822864a40879b423db5573302032b004775ab71309b9a66"), "Operator": (35, 2333, "4139b8817e1bbbf00ad61ec62a7bfaad04c05ec202ba96fcab4a261466a27c80")}


def normalize(actions, root_uuid):
    identifiers = {root_uuid: "ROOT"}

    def walk(value):
        if isinstance(value, dict):
            return {key: walk(value[key]) for key in sorted(value)}
        if isinstance(value, list):
            return [walk(item) for item in value]
        if isinstance(value, str) and re.fullmatch(r"[0-9A-F]{8}(?:-[0-9A-F]{4}){3}-[0-9A-F]{12}", value):
            identifiers.setdefault(value, f"ID-{len(identifiers)}")
            return identifiers[value]
        return value
    return walk(actions)


class RoleBundles(unittest.TestCase):
    def test_each_client_choice_preserves_the_complete_original_operation(self):
        folder = {"filename": "account-specific-test-folder"}
        for maker, operations in [(build.client_bundle, build.CLIENT_MENU)]:
            bundle = maker(folder)
            root = bundle.actions[0]["WFWorkflowActionParameters"]
            menu = bundle.actions[1]["WFWorkflowActionParameters"]
            group = menu["GroupingIdentifier"]
            self.assertEqual(menu["WFMenuItems"], [label for label, _ in operations])
            self.assertIn(f"build {build.BUILD}", menu["WFMenuPrompt"])
            cases = [i for i, a in enumerate(bundle.actions)
                     if a["WFWorkflowActionParameters"].get("GroupingIdentifier") == group
                     and a["WFWorkflowActionParameters"].get("WFControlFlowMode") == 1]
            self.assertEqual(len(cases), len(operations))
            for index, (label, operation) in enumerate(operations):
                begin = cases[index]
                end = cases[index + 1] if index + 1 < len(cases) else len(bundle.actions) - 1
                self.assertEqual(bundle.actions[begin]["WFWorkflowActionParameters"]["WFMenuItemTitle"], label)
                body = bundle.actions[begin + 1:end]
                self.assertEqual(action_name(body[-1]), "exit")
                original = operation(folder)
                old_root = original.actions[0]["WFWorkflowActionParameters"]["UUID"]
                self.assertEqual(normalize(body[:-1], root["UUID"]), normalize(original.actions[1:], old_root), label)

    def test_each_role_has_one_binding_and_no_run_shortcut_dependencies(self):
        for maker in build.BUNDLES:
            folder = {"filename": maker.__name__}
            bundle = maker(folder)
            bindings = [a["WFWorkflowActionParameters"]["WFFile"] for a in bundle.actions if action_name(a) == "file"]
            self.assertEqual(bindings, [folder])
            self.assertNotIn("runworkflow", [action_name(a) for a in bundle.actions])
            self.assertEqual(bundle.questions, [])

    def test_client_has_no_operator_menu_or_delete_action(self):
        bundle = build.client_bundle({"filename": "test"})
        self.assertEqual(bundle.actions[1]["WFWorkflowActionParameters"]["WFMenuItems"],
                         ["Register", "New Product", "Update Stock", "Fix Product", "Print Product Label"])
        self.assertNotIn("file.delete", [action_name(a) for a in bundle.actions])

    def test_released_shortcuts_change_only_with_a_new_build_number(self):
        """If this fails, raise that role's build number, then update it here and release it on purpose."""
        for role, maker, number in [("Client", build.client_bundle, build.BUILD), ("Operator", build.operator_bundle, build.OPERATOR_BUILD)]:
            with self.subTest(role=role):
                bundle = maker({"filename": "test"})
                graph = normalize(bundle.actions, bundle.actions[0]["WFWorkflowActionParameters"]["UUID"])
                digest = hashlib.sha256(json.dumps(graph, sort_keys=True, ensure_ascii=False).encode()).hexdigest()
                self.assertEqual((number, len(bundle.actions), digest), RELEASED[role])

    def test_operator_offers_exactly_three_top_level_actions(self):
        bundle = build.operator_bundle({"filename": "test"})
        menu = bundle.actions[1]["WFWorkflowActionParameters"]  # The first thing after the folder binding.
        self.assertEqual(menu["WFMenuItems"], ["Find a product", "Browse products", "View or manage product photos"])
        self.assertIn(f"build {build.OPERATOR_BUILD}", menu["WFMenuPrompt"])
        prompts = {item for a in bundle.actions for item in a["WFWorkflowActionParameters"].get("WFMenuItems", [])}
        for removed in ("Register", "Work on Product", "Publish Products", "Process Stock Requests", "Export to Numbers",
                        "Start a new product", "Correct a product's prices", "Move a product back"):
            self.assertNotIn(removed, prompts)

    def test_operator_can_only_write_galleries_labels_photo_links_and_their_log(self):
        bundle = build.operator_bundle({"filename": "test"})
        names = [action_name(a) for a in bundle.actions]
        self.assertNotIn("file.delete", names)
        self.assertNotIn("file.move", names)
        for action in bundle.actions:
            if action_name(action) == "documentpicker.save":
                path = action["WFWorkflowActionParameters"]["WFFileDestinationPath"]
                path = path["Value"]["string"] if isinstance(path, dict) else path
                self.assertTrue(path.startswith(("galleries/", "gallery-assets/", "gallery-history/", "log/", "products/",
                                                 "photo-links/", "photo-pending/", "\ufffc")), path)
