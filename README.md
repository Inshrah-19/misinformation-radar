# Misinformation Radar

A workspace for the Misinformation Radar project. The project is organized so
that notebooks can use shared code from `src/`, while data moves from original
downloads in `data/raw/` through `data/interim/` to clean outputs in
`data/processed/`.

## Project layout

- `data/raw/` — original downloads; keep these files unchanged.
- `data/interim/` — temporary and intermediate data.
- `data/processed/` — final clean data files.
- `notebooks/` — numbered, exploratory and analytical notebooks.
- `src/` — reusable code shared across notebooks and the demo.
- `models/` — saved model artifacts.
- `reports/figures/` — figures used in reports and presentations.
- `tableau/` — Tableau workbooks and related assets.
- `app/` — future Streamlit demo.
- `docs/` — project proposals, decisions, and experiment notes.

## Getting started

1. Create and activate a Python virtual environment.
2. Install dependencies with `pip install -r requirements.txt`.
3. Copy `.env.example` to `.env` and add credentials only when needed.
4. Start with the notebooks in numerical order.

Do not commit credentials or private data. Keep original downloads in
`data/raw/` unchanged; write transformed outputs to the appropriate downstream
data directory.
