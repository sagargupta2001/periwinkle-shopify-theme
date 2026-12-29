#!/usr/bin/env python3
"""Stage the single signed Client bundle in a versioned shared folder.

python3 stage_client_release.py <signed client dir> <shared destination dir> --folderref <client-folderref.shortcut>
Run build.py with client-folderref.shortcut and --role client first.
"""
import argparse
import hashlib
import json
from pathlib import Path

from build import BUILD, CLIENT_MENU, client_bundle, read_folder_reference, read_workflow
from operations_config import ROOT_NAME


def stage(source, destination, folderref):
    destination = Path(destination)
    expected = {client_bundle({"filename": "manifest"}).name + ".shortcut"}
    files = {file.name: file for file in source.glob("*.shortcut")}
    if set(files) != expected:
        raise ValueError(f"Expected only the client shortcuts. Missing: {sorted(expected - set(files))}; "
                         f"unexpected: {sorted(set(files) - expected)}")
    payloads = {name: file.read_bytes() for name, file in files.items()}
    for name, content in payloads.items():
        if not content or content.startswith(b"bplist"):
            raise ValueError(f"Not a signed shortcut: {name}")
        target = destination / name
        if target.exists() and target.read_bytes() != content:
            raise ValueError(f"A different release already exists at {target}; use a new version folder")
    expected_folder = read_folder_reference(str(folderref))
    if expected_folder.get("filename") != ROOT_NAME:
        raise ValueError("Client account reference must select the new Periwinkle Operations folder")
    for name, file in files.items():
        workflow = read_workflow(str(file))
        actions = workflow["WFWorkflowActions"]
        if actions[0]["WFWorkflowActionParameters"].get("WFFile") != expected_folder:
            raise ValueError("Client bundle does not match the supplied client account folder reference")
        menu = actions[1]["WFWorkflowActionParameters"]
        if menu.get("WFMenuItems") != [label for label, _ in CLIENT_MENU] or menu.get("WFMenuPrompt") != f"Periwinkle - Client (build {BUILD})":
            raise ValueError("Expected the self-contained Client role menu")
    manifest = {"build": BUILD, "role": "client", "files": {
        name: {"bytes": len(content), "sha256": hashlib.sha256(content).hexdigest()}
        for name, content in sorted(payloads.items())}}
    # Account-bound installers may be handed off through Shortcut Exchange as
    # well as the historical shortcuts/version directory.
    parts = destination.parts
    breadcrumb = (" → ".join(parts[parts.index(ROOT_NAME):]) if ROOT_NAME in parts else
                  f"{ROOT_NAME} → shortcuts → {destination.name}")
    settings_file = (Path(*parts[:parts.index(ROOT_NAME) + 1]) / "settings.json"
                     if ROOT_NAME in parts else None)
    active = bool(settings_file and settings_file.exists()
                  and json.loads(settings_file.read_text()).get("mode") == "active")
    rollout = ("The shared-folder switch is complete. Register, New Product, Update Stock,\n"
               "Fix Product and Print Product Label are available in this installed shortcut.\n"
               "Use Periwinkle Operations for all product work. Replace the installed Client\n"
               "with this build."
               if active else
               "Register is available while Sagar finishes the shared-folder cutover. New Product,\n"
               "Update Stock, Fix Product and Print Product Label require that cutover to be\n"
               "complete; installing alone does not enable them. Tell Sagar when the Register\n"
               "check passes. The same installed shortcut supports all menu actions after cutover.\n"
               "Keep any separate older product-writing tiles unused during the handoff.")
    launch = ("Start from the Shortcuts app tile. The current shared folder is active."
              if active else "Start from the Shortcuts app tile. Use the remaining actions only after Sagar\nconfirms cutover is complete.")
    readme = f"""Periwinkle client shortcut — build {BUILD}

Install on the CLIENT'S iPhone from Files:
iCloud Drive → {breadcrumb}

Install the ONE file: Periwinkle - Client.shortcut. Choose Replace when updating.
Its first menu offers Register, New Product, Update Stock, Fix Product and
Print Product Label. One operation runs per launch. This copy is bound to the
CLIENT account; the operator's testing copy must remain private.

WHAT'S NEW — BUILD 34
New Product has a new category, Accessory, for pouches and similar items. It asks for
the colour. Each colour gets its own SKU, photos, quantity and label:
  1. Save the first colour as a New item.
  2. For the next colour, open New Product → Accessory again and choose Another colour
     of an existing item. Enter the number of a colour already saved. You can copy its
     prices, weight and material. Add only the new colour's photos.
On the website the colours appear as one product. Other categories work as before.
From build 33: finding and browsing products, stock updates and labels open faster.

FIRST CHECK AFTER INSTALLATION
Open Periwinkle - Client → Register → Find a product → Saree → 1.
Expect the existing lavender saree: its model cover opens first, then the one
original photo. Product details show Photos 1 and Cover Approved hero.
Allow access to the selected shared folder if iPhone asks.

{rollout}

New Product: accept or change the suggested category number and item-only weight,
enter prices and optional Fabric / material, and enter the number of identical
pieces under that SKU. Initial quantity starts at 1. Review the product photos,
then confirm the SKU, prices, weight and quantity. Weight defaults are estimates;
change them or leave blank if unknown. Home Furnishing (HFR), Home Decor (HOM)
and Accessory (ACC) have no fixed default. You can enter grams or e.g. 0.5 kg.

Update Stock → Add stock to this SKU sends the operator a request to add the
number of pieces entered to a live Shopify listing.

CATEGORY AVAILABILITY — BUILD 24
New Product reads the selected category's enabled/paused state from shared
settings on every run, before numbering, prices, photos or saving. A paused
category shows a clear message and stops. Missing/invalid settings stop intake.
The category menu still lists all categories so existing-product menus keep
their familiar layout. Register, existing-product photos, corrections, stock and
labels remain available for paused categories. Future pauses/reopening use
shared settings and need no reinstall of build 24. Older builds ignore this
setting and must be replaced before relying on the block. Sagar will confirm
the policy in force; installing alone does not retire another older tile.

Fabric / material is optional for every category (cotton, silk-cotton blend,
wood, metal, etc.). Enter only what is known; leave blank if unknown. No blend
percentages, purity or allergy-suitability claims are inferred. Register and
exports show the value. Client → Fix Product → Correct fabric / material can
correct or clear material on NEW, IN_PROGRESS, READY_TO_PUBLISH or LIVE products. Material
corrections do not alter photos, prices or stock, and do not update Shopify.
For a two-piece salwar set, add a separate sentence such as “Set includes: top
and bottom only” or “Set includes: top and dupatta only”. The listing will show
the included pieces separately from the fabric wording.

All original photos are saved in Drive. Shared Album posting is optional.
If copying stops, use Fix Product → Manage product photos to finish that SKU;
do not create another product. Photo corrections keep prior revisions and reset
old generated-image approval. Confirm the physical SKU label before relinking.

PHOTO REFERENCES — BUILD 26
Add photos keeps the current cover linked while adding the new originals.
It displays Previous cover / source review pending until the expanded source
gallery is reviewed. This is useful for added dimensions or detail photos.
Replacing/removing source photos still clears the cover. Photo edits do not
automatically change Shopify images, prices or publication.

Register browses current records by status/category or finds an SKU, shows its
photos/count, prices, weight and current stock/publication status. Once
prepared, the generated Shopify hero is the recognisable cover; a draft image
is labelled and does not mean the product is LIVE. Cover index/Problems are
snapshots refreshed by the operator; Browse/Find reads the current register.

Fix Product can correct material for any current product. Prices/weight and wrong-SKU cancellation are NEW-only.
After work starts, ask the operator to correct prices or weight. A pending stock
request must be completed or rejected before submitting another for that SKU.

Print Product Label reads the current register selling price and prepares the
SKU + price PDF. NIIMBOT Add and Print remain manual; verify the B1/roll and
actual printed layout. Reprint existing products without another submission.
Cost price never appears on the label.

{launch} Installing does not reset product data.

Keep this version folder for reinstalling. manifest.json records file hashes.
"""
    destination.mkdir(parents=True, exist_ok=True)
    for name, content in payloads.items():
        (destination / name).write_bytes(content)
    (destination / "README.txt").write_text(readme, encoding="utf-8")
    (destination / "manifest.json").write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")
    for name, content in payloads.items():
        if (destination / name).read_bytes() != content:
            raise OSError(f"Copy verification failed: {name}")
    return manifest


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path)
    parser.add_argument("destination", type=Path)
    parser.add_argument("--folderref", type=Path, required=True, help="client account folder reference used for signing")
    args = parser.parse_args()
    manifest = stage(args.source, args.destination, args.folderref)
    print(f"Verified {len(manifest['files'])} signed client shortcuts in {args.destination}")


if __name__ == "__main__":
    main()
