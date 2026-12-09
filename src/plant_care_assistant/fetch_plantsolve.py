import json
import time
import urllib.request
from pathlib import Path

BASE_URL = "https://www.plantsolve.com/api/v1"
OUT_PATH = Path("data/plantsolve/plants.json")


def _get_json(url: str):
    req = urllib.request.Request(url, headers={"User-Agent": "plant-care-assistant"})
    with urllib.request.urlopen(req, timeout=30) as resp:
        return json.load(resp)


def save_plantsolve_data():
    index = _get_json(f"{BASE_URL}/plants/index.json")
    plants = []
    for i, entry in enumerate(index, 1):
        plants.append(_get_json(f"{BASE_URL}/plants/{entry['slug']}.json"))
        print(f"[{i}/{len(index)}] {entry['slug']}")
        time.sleep(0.1)  

    OUT_PATH.parent.mkdir(parents=True, exist_ok=True)
    OUT_PATH.write_text(json.dumps(plants, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"Saved {len(plants)} plants to {OUT_PATH}")


