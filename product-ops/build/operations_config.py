"""Shared release constants and explicit Mac-root selection; never auto-cut over."""
import json
import os
from pathlib import Path

BUILD = 23
SCHEMA_VERSION = 2
ROOT_ID = "periwinkle-operations-v2"
ROOT_NAME = "Periwinkle Operations"
LEGACY_ROOT = "~/Library/Mobile Documents/com~apple~CloudDocs/Periwinkle Product Operations"
ROOT_CONFIG = Path(__file__).resolve().parents[1] / "local/operations-root.json"
CATEGORIES = [("Saree", "SAR"), ("Salwar Kameez", "SKZ"), ("Miniature", "MIN"),
              ("Readymades", "RED"), ("Dupatta", "DUP"), ("Home Decor", "HOM"),
              ("Home Furnishing", "HFR"), ("Jewellery", "JEW")]
WEIGHT_DEFAULTS = {"SAR": 500, "SKZ": 750, "MIN": 250, "DUP": 250, "JEW": 100}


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
