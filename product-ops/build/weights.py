"""Optional item-only grams, with an explicit estimate/measurement source."""
from decimal import Decimal, InvalidOperation
import re

from operations_config import WEIGHT_DEFAULTS


def parse_weight(value, *, source="entered"):
    if value is None or (isinstance(value, str) and not value.strip()):
        return {"weightGrams": None, "weightBasis": "", "weightSource": "unknown"}
    if isinstance(value, bool):
        raise ValueError("Weight must be a positive number in g or kg")
    match = re.fullmatch(r"\s*([0-9]+(?:\.[0-9]+)?)\s*(g|kg)?\s*", str(value), re.I)
    if not match:
        raise ValueError("Weight must be a positive number in g or kg")
    try:
        grams = Decimal(match[1]) * (1000 if (match[2] or "g").lower() == "kg" else 1)
        if not grams.is_finite() or grams <= 0:
            raise ValueError("Weight must be positive; leave it blank if unknown")
    except InvalidOperation as error:
        raise ValueError("Invalid weight") from error
    if source not in {"entered", "category_estimate"}:
        raise ValueError("Unknown weight source")
    return {"weightGrams": int(grams) if grams == int(grams) else float(grams),
            "weightBasis": "item_only", "weightSource": source}


def shipping_weight(row):
    """Per-item values win. Legacy defaults stay estimates; no HFR/HOM guess."""
    if row.get("weightGrams") not in (None, ""):
        if row.get("weightBasis") not in {"item_only", "packed"}:
            raise ValueError("Known weight needs an explicit measurement basis")
        result = parse_weight(row["weightGrams"], source=row.get("weightSource", "entered"))
        return {**result, "weightBasis": row["weightBasis"]}
    code = row["sku"].split("-")[1]
    return parse_weight(WEIGHT_DEFAULTS.get(code), source="category_estimate")
