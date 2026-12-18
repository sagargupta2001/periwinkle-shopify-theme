#!/usr/bin/env python3
"""Generate a private offline cover index and Problems snapshot from current data."""
import argparse
import base64
from datetime import datetime
from html import escape, unescape
from io import BytesIO
import json
from pathlib import Path
import re
from zoneinfo import ZoneInfo

from gallery_ops import Gallery, RegisterError
from operations_config import operations_root
from read_register import read_register

VIEW_PATH = "views/visual-register.html"
PROBLEMS_PATH = "views/problems.json"
CARD_PATTERN = re.compile(r'<article data-search="[^"]*" data-status="([^"]*)" data-category="([^"]*)">'
                          r'.*?<h2>([^<]*)</h2>.*?</article>', re.DOTALL)

def thumbnail(path):
    from PIL import Image, ImageOps
    with Image.open(path) as source:
        image = ImageOps.exif_transpose(source).convert("RGB")
        image.thumbnail((240, 300))
        output = BytesIO()
        image.save(output, format="JPEG", quality=75)
    return "data:image/jpeg;base64," + base64.b64encode(output.getvalue()).decode()


def render_cards(gallery, rows):
    root = gallery.register.root
    problems = []
    cards, owners = [], {}
    for row in rows:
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
    return cards, problems


def render_page(cards, problems, refreshed_skus=()):
    created = datetime.now(ZoneInfo("Asia/Kolkata")).isoformat(timespec="seconds")
    scope = ", ".join(refreshed_skus)
    timestamp = f"Cards refreshed at {created} for {scope}" if scope else f"Snapshot: {created}"
    card_fields = [CARD_PATTERN.fullmatch(card).groups() for card in cards]
    options = lambda values: "".join(f'<option>{escape(v)}</option>' for v in sorted(set(values)))
    status_options = options(unescape(status) for status, _, _ in card_fields)
    category_options = options(unescape(category) for _, category, _ in card_fields)
    issues = "".join(f"<li>{escape(p)}</li>" for p in problems) or "<li>No problems detected in this snapshot.</li>"
    return f'''<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>Periwinkle Visual Register</title><style>
body{{font:16px system-ui;background:#f5f2ed;color:#282337;margin:24px}}h1{{margin-bottom:8px}}.filters{{display:flex;gap:12px;flex-wrap:wrap;margin:24px 0}}input,select{{font:inherit;padding:10px;border:1px solid #b9afc9;border-radius:8px}}main{{display:grid;grid-template-columns:repeat(auto-fill,minmax(220px,1fr));gap:20px}}article{{background:white;border-radius:12px;overflow:hidden;padding:14px}}img,.placeholder{{width:100%;aspect-ratio:4/5;object-fit:contain;background:#ece8f0}}h2{{font-size:18px}}p{{font-size:14px}}.badge{{color:#62438c}}.problem{{color:#9f2424}}[hidden]{{display:none}}summary{{cursor:pointer}}</style>
<h1>Periwinkle Visual Register</h1><p>{escape(timestamp)}. Re-export after changes. The shortcut's product details read the current register.</p>
<div class="filters"><input id="search" placeholder="Find SKU or block reason" aria-label="Find products"><select id="status" aria-label="Status"><option value="">All statuses</option>{status_options}</select><select id="category" aria-label="Category"><option value="">All categories</option>{category_options}</select></div>
<main>{''.join(cards)}</main><details><summary>Problems and identity blocks ({len(problems)})</summary><ul>{issues}</ul></details>
<script>function filter(){{const q=document.getElementById('search').value.toLowerCase(),s=document.getElementById('status').value,c=document.getElementById('category').value;document.querySelectorAll('article').forEach(a=>a.hidden=!(a.dataset.search.includes(q)&&(!s||a.dataset.status===s)&&(!c||a.dataset.category===c)));}}document.querySelectorAll('input,select').forEach(x=>x.addEventListener('input',filter));</script></html>'''


def render(root):
    register = read_register(str(root))
    cards, gallery_problems = render_cards(Gallery(root), register["products"])
    problems = [*register["problems"], *gallery_problems]
    return render_page(cards, problems), problems


def save_views(register, html, problems):
    register.atomic(VIEW_PATH, html.encode("utf-8"))
    register.atomic(PROBLEMS_PATH, json.dumps({"problems": problems}, indent=2).encode("utf-8"))


def refresh_cards(root, skus):
    gallery = Gallery(root)
    register = gallery.register
    skus = sorted({register.key(sku).upper() for sku in skus})
    with register.lock(staged_gallery_preparation=True):
        view_path = register.path(VIEW_PATH)
        if not view_path.is_file() or not register.path(PROBLEMS_PATH).is_file():
            raise RegisterError("Export the full Visual Register once before refreshing individual cards")
        html = view_path.read_text()
        body = re.search(r"<main>(.*)</main>", html, re.DOTALL)
        matches = list(CARD_PATTERN.finditer(body[1])) if body else []
        cards = {unescape(match[3]): match[0] for match in matches}
        if not body or len(cards) != len(matches) or "".join(match[0] for match in matches) != body[1]:
            raise RegisterError("Existing Visual Register could not be read without losing cards")
        rows = [register.snapshot(sku)["row"] for sku in skus]
        replacements, current_problems = render_cards(gallery, [{**row, "status": row["productStatus"]} for row in rows])
        for sku, card in zip(skus, replacements, strict=True):
            cards[sku] = card
        previous_problems = register.json(PROBLEMS_PATH)["problems"]
        prefixes = tuple(sku + ": " for sku in skus)
        problems = list(dict.fromkeys([*(p for p in previous_problems if not p.startswith(prefixes)), *current_problems]))
        updated = render_page([cards[sku] for sku in sorted(cards)], problems, refreshed_skus=skus)
        save_views(register, updated, problems)
        if view_path.read_text() != updated or register.json(PROBLEMS_PATH)["problems"] != problems:
            raise RegisterError("Could not verify the saved Visual Register refresh")
    return {"refreshedSkus": skus, "verified": True, "problems": current_problems}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", default=operations_root())
    parser.add_argument("--sku", action="append", help="refresh only this card in the existing export; repeat for more SKUs")
    args = parser.parse_args()
    if args.sku:
        print(json.dumps(refresh_cards(args.root, args.sku)))
        return
    register = Gallery(args.root).register
    view_path = register.path(VIEW_PATH)
    previous = view_path.read_bytes() if view_path.exists() else None
    html, problems = render(args.root)
    with register.lock(staged_gallery_preparation=True):
        if (view_path.read_bytes() if view_path.exists() else None) != previous:
            raise RegisterError("Visual Register changed during the full export; rerun against the latest view")
        save_views(register, html, problems)
    print(f"Visual register refreshed; {len(problems)} problems/blocks recorded")


if __name__ == "__main__":
    main()
