"""Separate SKZ set contents from client-supplied fabric wording."""
import re


CONTENTS = re.compile(
    r"(?:(?P<label>\b(?:(?:this\s+|the\s+)?(?:kurta\s+|salwar\s+)?set\s+(?:includes|contains|has)\s*:?\s*"
    r"|this\s+is\s+a\s+(?:kurta\s+|salwar\s+)?set\s+with\s+only\s+"
    r"|(?:set contents|pieces included)\s*:\s*)(?:only\s+)?)"
    r"|\b(?P<only_before>only)\s+|\b(?=(?:(?:a|the)\s+)?(?:top|kurta|kameez)\b))"
    r"(?:(?:a|the)\s+)?(?:top|kurta|kameez)"
    r"(?P<lining>\s*,\s*(?:an?\s+)?(?:inner\s+)?lining(?:\s+for\s+the\s+(?:top|kurta|kameez))?\s*,?)?"
    r"\s+(?:and|&)\s+(?:(?:a|the)\s+)?"
    r"(?P<piece>bottom(?:s)?|pants|trousers|dupatta)"
    r"(?:\s+(?P<only_after>only))?"
    r"\s*(?=$|[.,;\n])",
    re.IGNORECASE,
)


def listing_material(sku, value):
    """Return (fabric wording, declared components), retaining the original Register value."""
    if value is None:
        value = ""
    if not isinstance(value, str):
        raise ValueError("Fabric/material must be optional text")
    if not sku.startswith("PBS-SKZ-"):
        return value, None

    pieces = set()
    includes_lining = False
    spans = []
    for match in CONTENTS.finditer(value):
        if not any(match[group] for group in ("label", "only_before", "only_after")):
            continue
        piece = "dupatta" if match["piece"].lower() == "dupatta" else "bottom"
        pieces.add(piece)
        includes_lining |= match["lining"] is not None
        start, end = match.span()
        # Keep the punctuation of complete fabric sentences and drop the separator
        # attached to a removed contents clause.
        if end < len(value) and value[end] in ".,;":
            end += 1
        while start > 0 and value[start - 1] in " \t,;":
            start -= 1
        spans.append((start, end))
    if len(pieces) > 1:
        raise ValueError("Conflicting SKZ contents declarations")
    if not pieces:
        return value, None

    fabric = value
    for start, end in reversed(spans):
        separator = " " if fabric[:start].rstrip().endswith(".") else ""
        fabric = fabric[:start] + separator + fabric[end:]
    components = ("top", "lining", pieces.pop()) if includes_lining else ("top", pieces.pop())
    return fabric.strip(" \t\r\n,;"), components
