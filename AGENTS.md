# Notes for AI assistants

- Data changes go in `data/raw/*.txt`, never by hand in the JSON or `dist/`. Rebuild with `python3 scripts/build_data.py && python3 scripts/build_site.py` and commit `data/*.json` and `dist/index.html` together with the raw change.
- Say where each new fact came from (a URL in the commit message or PR), and mark anything uncertain.
- When a new Alliance War season starts, add `data/raw/aw<season>.txt` and a matching block in `build_data.py`, and update the season label shown in the app.
- Keep it an original fan tool: no Kabam or Marvel logos, game art or ripped assets.
- Coordinate through Linear (team "mcoc website"): move the issue to In Progress before you start it.
