"""Rebuild in a temporary directory and verify checked-in artifacts."""
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
ARTIFACTS = ("data/champions.json", "data/aw-season-71.json", "data/extra.json", "dist/index.html")


def main():
    with tempfile.TemporaryDirectory(prefix="mcoc-check-") as directory:
        work = Path(directory)
        for folder in ("data", "scripts", "src"):
            shutil.copytree(ROOT / folder, work / folder)
        for script in ("build_data.py", "build_site.py"):
            result = subprocess.run(
                [sys.executable, str(work / "scripts" / script)],
                cwd=work, capture_output=True, text=True, encoding="utf-8",
                errors="replace",
            )
            output = result.stdout + result.stderr
            print(output, end="")
            if result.returncode or re.search(r"(?m)^(UNMATCHED:|mastery prerequisite not found:|preset mastery not found:)", output):
                print(f"FAIL: {script} reported an error or unmatched name.", file=sys.stderr)
                return 1
        stale = [
            name for name in ARTIFACTS
            if not (ROOT / name).is_file()
            or not (work / name).is_file()
            or (ROOT / name).read_bytes() != (work / name).read_bytes()
        ]
        if stale:
            print("FAIL: generated artifacts differ: " + ", ".join(stale), file=sys.stderr)
            print("Run python3 scripts/build_data.py && python3 scripts/build_site.py and commit the outputs.", file=sys.stderr)
            return 1
    print("PASS: builds succeeded, no unmatched names, all artifacts current.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
