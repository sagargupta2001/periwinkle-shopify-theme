#!/usr/bin/env python3
"""Prepare an isolated phone-test tree beneath the new shared root. Never reset it."""
import argparse
import json
from pathlib import Path
import subprocess
import sys

from operations_config import ROOT_NAME


def prepare(root):
    root = Path(root).expanduser().resolve()
    if root.name != ROOT_NAME or not (root / "settings.json").is_file():
        raise ValueError("Choose the staged Periwinkle Operations root")
    fixture = root / "testing/build-22"
    if fixture.is_symlink() or any(p.is_symlink() for p in (root / "testing",)):
        raise ValueError("A test fixture cannot be a symlink")
    settings = fixture / "settings.json"
    if settings.exists():
        if json.loads(settings.read_text()).get("fixtureKey") != "periwinkle-build22-fixture":
            raise ValueError("Existing folder is not this release's test fixture")
        return fixture
    if fixture.exists() and any(fixture.iterdir()):
        raise ValueError("Do not initialize over an existing nonempty folder")
    subprocess.run([sys.executable, str(Path(__file__).with_name("setup_folder.py")), str(fixture)],
                   check=True, capture_output=True)
    value = json.loads(settings.read_text())
    value.update(mode="active", fixtureKey="periwinkle-build22-fixture")
    settings.write_text(json.dumps(value, indent=2) + "\n")
    return fixture


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("root", type=Path)
    args = parser.parse_args()
    print(prepare(args.root))
