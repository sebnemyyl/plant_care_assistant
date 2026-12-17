import http.client
import json
import time
import urllib.error
import urllib.request
from pathlib import Path

from preprocessing_helper import load_valid_rows, toxic_flag
from preprocessing_helper import range as value_range  # avoid shadowing builtin range

BASE_URL = "https://www.plantsolve.com/api/v1"
OUT_PATH = Path("data/plantsolve/plants.json")
FLORADB_PATH = Path("data/floradb-houseplants-care-sample/floradb_sample.csv")


def load_floradb(path=FLORADB_PATH):
    """Load FloraDB rows, dropping any row where scientific_name is missing."""
    rows = load_valid_rows(path, fields=("scientific_name",))
    for row in rows:
        row["is_toxic_to_dogs"] = toxic_flag(row["is_toxic_to_dogs"])
        row["is_toxic_to_cats"] = toxic_flag(row["is_toxic_to_cats"])
        row["lux_range"] = value_range(row["min_lux"], row["max_lux"], " lux")
        row["temp_range"] = value_range(row["min_temp_celsius"], row["max_temp_celsius"], " °C")
    return rows


def _get_json(url: str, retries: int = 3):
    """Fetch JSON, retrying with a growing pause if the connection drops."""
    req = urllib.request.Request(url, headers={"User-Agent": "plant-care-assistant"})
    for attempt in range(1, retries + 1):
        try:
            with urllib.request.urlopen(req, timeout=30) as resp:
                return json.load(resp)
        except (urllib.error.URLError, http.client.HTTPException, TimeoutError) as err:
            if attempt == retries:
                raise
            wait = 5 * attempt
            print(f"  {url} failed ({err}); retrying in {wait}s")
            time.sleep(wait)


def save_plantsolve_data():
    index = _get_json(f"{BASE_URL}/plants/index.json")
    plants = []
    for i, entry in enumerate(index, 1):
        plants.append(_get_json(f"{BASE_URL}/plants/{entry['slug']}.json"))
        print(f"[{i}/{len(index)}] {entry['slug']}")
        time.sleep(0.5)

    OUT_PATH.parent.mkdir(parents=True, exist_ok=True)
    OUT_PATH.write_text(json.dumps(plants, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"Saved {len(plants)} plants to {OUT_PATH}")



