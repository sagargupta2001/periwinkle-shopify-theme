"""Client packaging must not distribute operator-account bindings or helpers."""
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

import build
from stage_client_release import stage
from operations_config import ROOT_NAME


class ClientRelease(unittest.TestCase):
    def test_active_folder_readme_enables_normal_use_without_another_installer(self):
        with tempfile.TemporaryDirectory() as tmp:
            root=Path(tmp);folder={"filename":ROOT_NAME,"account":"client"}
            source,workflow=self.package(root,folder)
            operations=root/ROOT_NAME;operations.mkdir()
            (operations/'settings.json').write_text(json.dumps({'mode':'active'}))
            destination=operations/'Shortcut Exchange/Ready to Install'
            with patch('stage_client_release.read_folder_reference',return_value=folder),patch('stage_client_release.read_workflow',return_value=workflow):
                stage(source,destination,root/'client-ref')
            readme=(destination/'README.txt').read_text()
            self.assertIn('The shared-folder switch is complete',readme)
            self.assertIn('Replace the installed Client',readme)
            self.assertIn('using quantity entry or add-stock requests',readme)
            self.assertIn('Initial quantity starts at 1',readme)
            self.assertNotIn('installing alone does not enable them',readme)

    def test_shared_handoff_readme_names_actual_location_and_first_client_check(self):
        with tempfile.TemporaryDirectory() as tmp:
            root=Path(tmp); folder={"filename":ROOT_NAME,"account":"client"}
            source,workflow=self.package(root,folder)
            destination=root/ROOT_NAME/"Shortcut Exchange/Ready to Install"
            with patch("stage_client_release.read_folder_reference",return_value=folder),patch("stage_client_release.read_workflow",return_value=workflow):
                stage(source,destination,root/'client-ref')
            readme=(destination/'README.txt').read_text()
            self.assertIn('Periwinkle Operations → Shortcut Exchange → Ready to Install',readme)
            self.assertIn('Register → Find a product → Saree → 1',readme)
            self.assertIn('installing alone does not enable them',readme)
            self.assertNotIn('shortcuts → Ready to Install',readme)

    def package(self, root, binding):
        source = root / "signed"
        source.mkdir()
        shortcut = build.client_bundle(binding)
        (source / (shortcut.name + ".shortcut")).write_bytes(b"signed-fixture")
        return source, {"WFWorkflowActions": shortcut.actions}

    def test_stages_one_self_contained_client_file_and_actual_destination_in_readme(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp); folder = {"filename": ROOT_NAME, "account": "client"}
            source, workflow = self.package(root, folder)
            with patch("stage_client_release.read_folder_reference", return_value=folder), patch("stage_client_release.read_workflow", return_value=workflow):
                manifest = stage(source, root / "client-recovered", root / "client-ref")
            self.assertEqual(list(manifest["files"]), ["Periwinkle - Client.shortcut"])
            self.assertIn("shortcuts → client-recovered", (root / "client-recovered/README.txt").read_text())
            self.assertEqual(json.loads((root / "client-recovered/manifest.json").read_text()), manifest)

    def test_wrong_account_is_rejected_before_any_shared_files_are_written(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            source, workflow = self.package(root, {"filename": ROOT_NAME, "account": "operator"})
            with patch("stage_client_release.read_folder_reference", return_value={"filename": ROOT_NAME, "account": "client"}), patch("stage_client_release.read_workflow", return_value=workflow):
                with self.assertRaisesRegex(ValueError, "client account"):
                    stage(source, root / "shared", root / "client-ref")
            self.assertFalse((root / "shared").exists())

    def test_extra_old_operation_files_are_rejected(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            source, _ = self.package(root, {"filename": "client"})
            (source / "Periwinkle – New Product.shortcut").write_bytes(b"old-signed-file")
            with self.assertRaisesRegex(ValueError, "unexpected"):
                stage(source, root / "shared", root / "client-ref")
            self.assertFalse((root / "shared").exists())

    def test_previous_build_is_not_relabelled_as_the_current_release(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp); folder = {"filename": ROOT_NAME, "account": "client"}
            source, workflow = self.package(root, folder)
            workflow["WFWorkflowActions"][1]["WFWorkflowActionParameters"]["WFMenuPrompt"] = f"Periwinkle - Client (build {build.BUILD - 1})"
            with patch("stage_client_release.read_folder_reference", return_value=folder), patch("stage_client_release.read_workflow", return_value=workflow):
                with self.assertRaisesRegex(ValueError, "role menu"):
                    stage(source, root / "shared", root / "client-ref")
            self.assertFalse((root / "shared").exists())

    def test_old_folder_binding_cannot_be_packaged_as_build_22(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp); folder = {"filename": "Periwinkle Product Operations"}
            source, workflow = self.package(root, folder)
            with patch("stage_client_release.read_folder_reference", return_value=folder), patch("stage_client_release.read_workflow", return_value=workflow):
                with self.assertRaisesRegex(ValueError, "new Periwinkle Operations"):
                    stage(source, root / "shared", root / "client-ref")
            self.assertFalse((root / "shared").exists())
