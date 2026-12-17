import json
import os
import urllib.request


def load_plantsolve_documents():
    base_url = "https://plantsolve.com"
    os.makedirs("plantsolve_data", exist_ok=True)

    # 1. Download the plant index
    index_url = f"{base_url}/plants/index.json"
    with urllib.request.urlopen(index_url) as res:
        index_data = json.loads(res.read().decode())

    with open("plantsolve_data/index.json", "w", encoding="utf-8") as f:
        json.dump(index_data, f, indent=2)

    # 2. Fetch each full plant profile using its slug
    plants = index_data if isinstance(index_data, list) else index_data.get("plants", index_data.get("items", []))

    all_profiles = []
    for item in plants:
        slug = item["slug"]
        detail_url = f"{base_url}/plants/{slug}.json"
        with urllib.request.urlopen(detail_url) as res:
            profile = json.loads(res.read().decode())
            all_profiles.append(profile)

    # 3. Save everything into one combined JSON file
    with open("data/plantsolve/all_plants.json", "w", encoding="utf-8") as f:
        json.dump(all_profiles, f, indent=2)

    print(f"Downloaded {len(all_profiles)} plant profiles.")