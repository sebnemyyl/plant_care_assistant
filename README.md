
# 🌿 Houseplant Care Assistant

Ask questions about the plants in your home (watering, light, pet safety) and get answers grounded in source documents, with citations.

## Sources

### 🌱 FloraDB
A **free sample** of FloraDB: a structured dataset that turns subjective houseplant care advice — *"bright indirect light"*, *"water when dry"* — into **quantitative engineering metrics** (Lux thresholds, watering-day intervals, temperature and humidity ranges), joined to **ASPCA dog/cat toxicity** and grounded on the **GBIF Taxonomic Backbone**, with a GBIF source URL for each species-level match.

**This sample contains 100 plants across 28 botanical families** — a deliberate mix of species-level, genus-inferred, and unknown toxicity so you see the honest quality flags.

The **full dataset covers 270 curated care plants, 891 ASPCA toxicity records, 683 enriched species, and a 20,000+ species GBIF taxonomic index** (SQLite · CSV · JSON).

### 🌱 OpenPlantDB

| File | What |
|------|------|
| [`data/plants.json`](data/plants.json) | The full dataset — one rich JSON object per plant |
| [`data/plants.csv`](data/plants.csv) | The same data flattened to a spreadsheet-friendly CSV |
| [`data/zones.json`](data/zones.json) | USDA hardiness zones 1–13 with typical frost dates |
| [`schema/plants.sql.gz`](schema/plants.sql.gz) | Ready-to-load PostgreSQL (`CREATE TABLE` + upserts), gzipped |
| [`SCHEMA.md`](SCHEMA.md) | Field-by-field record schema |

Currently **294 plants** across vegetables, herbs, fruits, berries, flowers and
cover crops. (Run `python scripts/build.py` to see the live breakdown.)


Project steps

1. Set up dependencies
2. Collect documents
3. Preprocess with Unstructured
4. Chunk by title
5. Embed, store, retrieve
6. Generate answers
7. Evaluate and extend
