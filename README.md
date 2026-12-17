# 🌿 Houseplant Care Assistant

Ask questions about the plants in your home (watering, light, pet safety) and get answers grounded in plant care data, with citations like `[1]` pointing to the source records.

Example questions:
- Is a ponytail palm toxic to cats?
- How often should I water a snake plant?
- Why are my monstera's leaves turning yellow?

## How it works

This is a RAG (retrieval-augmented generation) pipeline built with LangChain:

1. **Load** plant records from FloraDB (CSV) and PlantSolve (API, cached to JSON).
2. **Chunk** them. PlantSolve plants are split by section (care, troubleshooting, FAQ), and each chunk starts with the plant's name. FloraDB rows are short, so each one stays a single chunk.
3. **Embed** the chunks with `BAAI/bge-base-en-v1.5` and store them in a local Chroma database (`chroma_db/`).
4. **Answer** questions: retrieve the 4 most similar chunks, give them to the LLM as numbered context, and have it answer only from that context. If the context doesn't contain the answer, it says it doesn't know.


## Setup

Requirements: Docker.

**1. Add your API key.** Create a `.env` file in the project root. `compose.dev.yaml` loads it into the container.



**2. Start the container:**

```bash
docker compose -f compose.dev.yaml up -d
```

If you change `.env` later, add `--force-recreate` so the container picks up the new values.

**3. Build the vector store.** Run this once, and again whenever the data changes:

```bash
docker compose -f compose.dev.yaml exec app uv run python src/main.py
```

The first run downloads the PlantSolve data to `data/plantsolve/plants.json` and the embedding model. Each run rebuilds `chroma_db/` from scratch.

**4. Ask questions:**

```bash
docker compose -f compose.dev.yaml exec app uv run python src/ask.py
```

Type a question at the prompt. Enter an empty line to quit.

To stop the container: `docker compose -f compose.dev.yaml down`.

## Data sources

### 🌱 FloraDB
A free sample of FloraDB, a structured dataset that turns subjective care advice ("bright indirect light", "water when dry") into numbers: lux thresholds, watering intervals, and temperature and humidity ranges. It includes ASPCA dog and cat toxicity data and links each species to the GBIF taxonomic backbone.

The sample has 100 plants across 28 botanical families. Location: `data/floradb-houseplants-care-sample/`.

### 🌱 PlantSolve
Houseplant care guides, troubleshooting and FAQs, fetched from the PlantSolve API (`https://www.plantsolve.com/api/v1`) and cached at `data/plantsolve/plants.json`.

### 🌱 OpenPlantDB
294 garden plants (vegetables, herbs, fruits, berries, flowers and cover crops) with USDA hardiness zones. Location: `data/openplantdb/`. Not used by the pipeline yet.


