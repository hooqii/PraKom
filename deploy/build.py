"""Build the static Vercel site with an isolated, disposable SQLite database."""
import os
import subprocess
import sys
import tempfile
from pathlib import Path


ROOT = Path(__file__).resolve().parent.parent


def run(*args):
    subprocess.run([sys.executable, *args], cwd=ROOT, env=os.environ.copy(), check=True)


with tempfile.TemporaryDirectory(prefix="formasi-vercel-") as tmp:
    os.environ["PRAKOM_DB_PATH"] = str(Path(tmp) / "prakom.sqlite")
    run("run.py", "init")
    run("run.py", "dashboard")
