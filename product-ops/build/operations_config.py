"""Shared release constants and explicit Mac-root selection; never auto-cut over."""
import json
import os
from pathlib import Path

BUILD = 34  # Client
OPERATOR_BUILD = 35  # Operator and the agent helpers; released separately from the Client
MINIMUM_BUILD = min(BUILD, OPERATOR_BUILD)  # New folders accept both current releases
SCHEMA_VERSION = 2
ROOT_ID = "periwinkle-operations-v2"
ROOT_NAME = "Periwinkle Operations"
LEGACY_ROOT = "~/Library/Mobile Documents/com~apple~CloudDocs/Periwinkle Product Operations"
ROOT_CONFIG = Path(__file__).resolve().parents[1] / "local/operations-root.json"
CATEGORIES = [("Saree", "SAR"), ("Salwar Kameez", "SKZ"), ("Miniature", "MIN"),
              ("Readymades", "RED"), ("Dupatta", "DUP"), ("Home Decor", "HOM"),
              ("Home Furnishing", "HFR"), ("Jewellery", "JEW"), ("Accessory", "ACC")]
COLOUR_CATEGORIES = {"ACC"}  # One SKU per colour, listed together as one product
# Plain words only: the colour is written into JSON and becomes a Shopify option value.
COLOUR_RULE = r"^[A-Za-z][A-Za-z \&\-]{0,39}$"
GROUP_RULE = r"^PBS-[A-Z]{3}-[0-9]{3,}-[0-9]{14}$"  # The item's first SKU and when it was saved
WEIGHT_DEFAULTS = {"SAR": 500, "SKZ": 750, "MIN": 250, "DUP": 250, "JEW": 100}
NEW_PRODUCT_CATEGORIES = {code: ("paused" if code in {"SAR", "MIN", "RED"} else "enabled")
                          for _, code in CATEGORIES}
NEW_PRODUCT_CATEGORY_REASONS = {
    "SAR": "New sarees are paused pending the client review of duplicate or mismatched photo assignments.",
    "MIN": "New miniatures are paused pending the client review of source-photo corrections.",
    "RED": "Readymades are not supported yet.",
}


def operations_root():
    override = os.environ.get("PERIWINKLE_OPERATIONS_ROOT")
    if override:
        return str(Path(override).expanduser())
    if ROOT_CONFIG.exists():
        config = json.loads(ROOT_CONFIG.read_text())
        if config.get("rootId") != ROOT_ID or not isinstance(config.get("activeRoot"), str):
            raise ValueError("Invalid operations-root configuration; restore the verified root pointer")
        return str(Path(config["activeRoot"]).expanduser())
    return str(Path(LEGACY_ROOT).expanduser())
