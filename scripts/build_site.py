"""Inline data/*.json into src/index.html and write dist/index.html (one self-contained file).
Run: python3 scripts/build_data.py && python3 scripts/build_site.py
"""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
champions = json.loads((ROOT / "data" / "champions.json").read_text(encoding="utf-8"))
aw = json.loads((ROOT / "data" / "aw-season-71.json").read_text(encoding="utf-8"))
payload = json.dumps({"champions": champions, "aw": aw}, ensure_ascii=False, separators=(",", ":"))
payload = payload.replace("</", "<\\/")  # keep the JSON from closing the <script> tag
html = (ROOT / "src" / "index.html").read_text(encoding="utf-8").replace("/*DATA*/", payload)
(ROOT / "dist").mkdir(exist_ok=True)
(ROOT / "dist" / "index.html").write_text(html, encoding="utf-8")
print("wrote dist/index.html", len(html) // 1024, "KB")
