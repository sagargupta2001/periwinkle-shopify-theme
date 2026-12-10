#!/usr/bin/env python3
"""Generate a private offline cover index and Problems snapshot from current data."""
import argparse
import base64
from datetime import datetime
from html import escape
from io import BytesIO
import json
from pathlib import Path
from zoneinfo import ZoneInfo

from gallery_ops import Gallery, RegisterError
from operations_config import operations_root
from read_register import read_register


def thumbnail(path):
    from PIL import Image, ImageOps
    with Image.open(path) as source:
        image = ImageOps.exif_transpose(source).convert("RGB")
        image.thumbnail((240, 300))
        output = BytesIO()
        image.save(output, format="JPEG", quality=75)
    return "data:image/jpeg;base64," + base64.b64encode(output.getvalue()).decode()


def render(root):
    root = Path(root)
    gallery = Gallery(root)
    register = read_register(str(root))
    problems = list(register["problems"])
    cards, owners = [], {}
    created = datetime.now(ZoneInfo("Asia/Kolkata")).isoformat(timespec="seconds")
    for row in register["products"]:
        sku = row["sku"]
        cover = ""
        label = "Cover pending"
        count = 0
        verification = "Missing gallery"
        block = ""
        job_path = root / "agent/jobs" / (sku.lower() + ".json")
        if job_path.exists():
            job = json.loads(job_path.read_text())
            if job.get("stage") == "blocked" or job.get("manualHold"):
                block = job.get("lastError") or "Manual hold"
        try:
            inspected = gallery.inspect(sku)
            manifest = inspected["manifest"]
            if manifest:
                count = len(manifest.get("sources", []))
                verification = manifest.get("verification", "awaiting_client")
                if manifest.get("state") != "complete" or count != manifest.get("savedCount") or count != manifest.get("expectedCount"):
                    problems.append(sku + ": incomplete source gallery")
                for sha in inspected["sourceHashes"]:
                    owners.setdefault(sha, set()).add(sku)
                if len(inspected["sourceHashes"]) != len(set(inspected["sourceHashes"])):
                    problems.append(sku + ": identical photos repeated in the source gallery")
                hero = manifest.get("cover")
                if hero:
                    cover = thumbnail(gallery.file(sku, hero))
                    label = ("Approved hero" if manifest.get("imageApproval") == "approved" else
                             "Previous cover · source review pending" if manifest.get("coverState") == "retained_pending_review" else
                             "Draft image")
                elif manifest.get("sources") and verification in {"confirmed", "client_confirmed"}:
                    cover = thumbnail(gallery.file(sku, manifest["sources"][0]))
            elif (root / "photo-links" / (sku.lower() + ".json")).exists():
                verification = "Legacy album link — gallery pending"
        except (OSError, ValueError, RegisterError) as error:
            problems.append(f"{sku}: {error}")
            verification = "Needs review"
        if block:
            problems.append(f"{sku}: {block}")
        material = row.get("material") or "Not provided"
        values = [sku, row["status"], row.get("stockStatus", ""), verification, block, material]
        search = escape(" ".join(str(v) for v in values).lower(), quote=True)
        image = f'<img src="{cover}" alt="{escape(sku)} cover">' if cover else '<div class="placeholder">Cover pending</div>'
        weight = row.get("weightGrams")
        weight_text = "Weight unknown" if weight in (None, "") else f"{weight} g · {row.get('weightSource', '')} · {row.get('weightBasis', '')}"
        cards.append(f'<article data-search="{search}" data-status="{escape(row["status"])}" data-category="{escape(sku.split("-")[1])}">{image}'
                     f'<p class="badge">{escape(label)}</p><h2>{escape(sku)}</h2><p>{escape(row["status"])} · {escape(row.get("stockStatus", ""))}</p>'
                     f'<p>₹{escape(str(row.get("sellingPrice", "")))} · {count} source photos</p><p>{escape(weight_text)}</p>'
                     f'<p>Fabric / material: {escape(str(material))}</p>'
                     f'<p>{escape(verification)}</p><p class="problem">{escape(block)}</p></article>')
    for skus in owners.values():
        if len(skus) > 1:
            problems.append("Identical source photo assigned to " + ", ".join(sorted(skus)))
    options = lambda values: "".join(f'<option>{escape(v)}</option>' for v in sorted(set(values)))
    status_options = options(r["status"] for r in register["products"])
    category_options = options(r["sku"].split("-")[1] for r in register["products"])
    issues = "".join(f"<li>{escape(p)}</li>" for p in problems) or "<li>No problems detected in this snapshot.</li>"
    return f'''<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>Periwinkle Visual Register</title><style>
body{{font:16px system-ui;background:#f5f2ed;color:#282337;margin:24px}}h1{{margin-bottom:8px}}.filters{{display:flex;gap:12px;flex-wrap:wrap;margin:24px 0}}input,select{{font:inherit;padding:10px;border:1px solid #b9afc9;border-radius:8px}}main{{display:grid;grid-template-columns:repeat(auto-fill,minmax(220px,1fr));gap:20px}}article{{background:white;border-radius:12px;overflow:hidden;padding:14px}}img,.placeholder{{width:100%;aspect-ratio:4/5;object-fit:contain;background:#ece8f0}}h2{{font-size:18px}}p{{font-size:14px}}.badge{{color:#62438c}}.problem{{color:#9f2424}}[hidden]{{display:none}}summary{{cursor:pointer}}</style>
<h1>Periwinkle Visual Register</h1><p>Snapshot: {escape(created)}. Re-export after changes. The shortcut's product details read the current register.</p>
<div class="filters"><input id="search" placeholder="Find SKU or block reason" aria-label="Find products"><select id="status" aria-label="Status"><option value="">All statuses</option>{status_options}</select><select id="category" aria-label="Category"><option value="">All categories</option>{category_options}</select></div>
<main>{''.join(cards)}</main><details><summary>Problems and identity blocks ({len(problems)})</summary><ul>{issues}</ul></details>
<script>function filter(){{const q=document.getElementById('search').value.toLowerCase(),s=document.getElementById('status').value,c=document.getElementById('category').value;document.querySelectorAll('article').forEach(a=>a.hidden=!(a.dataset.search.includes(q)&&(!s||a.dataset.status===s)&&(!c||a.dataset.category===c)));}}document.querySelectorAll('input,select').forEach(x=>x.addEventListener('input',filter));</script></html>''', problems


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", default=operations_root())
    args = parser.parse_args()
    html, problems = render(args.root)
    root = Path(args.root)
    root.joinpath("views").mkdir(exist_ok=True)
    root.joinpath("views/visual-register.html").write_text(html)
    root.joinpath("views/problems.json").write_text(json.dumps({"problems": problems}, indent=2))
    print(f"Visual register refreshed; {len(problems)} problems/blocks recorded")


if __name__ == "__main__":
    main()
