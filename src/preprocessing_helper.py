import csv

REQUIRED_FIELDS = ("plant_id", "scientific_name")

def clean(value):
    """Return None for missing info"""
    if value is None:
        return None
    text = str(value).strip()
    return None if text.lower() in {"", "nan", "none", "null", "na", "n/a"} else text


def has_required_fields(row, fields=REQUIRED_FIELDS):
    return all(clean(row.get(field)) is not None for field in fields)


def load_valid_rows(path, fields=REQUIRED_FIELDS):
    """Read a CSV and drop rows where any required field is missing."""
    with open(path, encoding="utf-8", newline="") as f:
        rows = list(csv.DictReader(f))
    valid = [row for row in rows if has_required_fields(row, fields)]
    print(f"{path}: kept {len(valid)} of {len(rows)} rows ({len(rows) - len(valid)} dropped)")
    return valid


def toxic_flag(value):
    """FloraDB stores toxicity as 1.0 / 0.0 / empty."""
    try:
        return "toxic" if float(value) == 1.0 else "non-toxic"
    except (TypeError, ValueError):
        return "no data"


def pet_safe_flag(value):
    """PlantSolve stores petSafe.cat / petSafe.dog as True (safe) / False (toxic)."""
    if value is True:
        return "non-toxic (safe)"
    if value is False:
        return "toxic"
    return "no data"


def range(low, high, unit=""):
    """Turns a minimum and a maximum into one short piece, eg, min_lux = 10000 and max_lux = 20000 --> "10000-20000 lux"."""
    low, high = clean(low), clean(high)
    if low and high:
        return f"{low}-{high}{unit}"
    return f"{low or high}{unit}" if (low or high) else None