# StudyPlanner

Simple Kivy-based study planner that tracks topics, subjects and study time, and generates a radar chart of subject confidence.

## Features
- Add subjects and topics
- Track study sessions and estimated times
- Store data in a local SQLite database
- Generate a subject confidence radar chart (Plotly)

## Requirements
- Python 3.8+
- Kivy
- Plotly and Kaleido (for rendering chart images)

Recommended packages (install with pip):

```bash
python -m venv .venv
source .venv/bin/activate
pip install kivy plotly kaleido
```

## Running
The app expects a path to an SQLite database file as the first argument. If the file does not exist it will be created.

```bash
python main.py my_study_db.db
```

Notes:
- The app writes generated radar chart PNGs to the `assets/` folder. Make sure the `assets` directory exists and is writable.
- `graph_generator.py` uses Plotly's image export (via Kaleido). If you see errors when exporting images, ensure `kaleido` is installed.

## Project structure
- `main.py` — Kivy application entrypoint
- `study_database.py` — SQLite-backed persistence
- `graph_generator.py` — Plotly radar chart generation
- `studyplanner.kv` — Kivy UI definitions
- `assets/` — fonts and generated images

## License
Add a license of your choice (for example MIT) before publishing to GitHub.
