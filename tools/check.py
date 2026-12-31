"""One-command check (the pre-commit hook runs this): tests, text lint, box gate, then a fresh build and its write ranges."""
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
STEPS = [["-m", "pytest", "-q", "tests"], ["tools/batches.py", "lint"], ["tools/markers.py", "english"],
         ["build.py"], ["tools/romcheck.py"]]
if not (ROOT / "work/disc-identity/assets").is_dir():  # romcheck's reference, made from the dump only
    STEPS.insert(-2, ["build.py", "--identity"])
for step in STEPS:
    code = subprocess.run([sys.executable, "-X", "utf8", *step], cwd=ROOT).returncode
    if code:
        sys.exit(code)
