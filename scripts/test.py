"""Check the installed competition scripts without running the installers."""

import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def main():
    for args in (
        ("unittest", "discover", "-s", "tests", "-v"),
        ("lehome_cli", "version"),
        ("lehome_cli", "status"),
    ):
        subprocess.run([sys.executable, "-B", "-m", *args], cwd=ROOT, check=True)


if __name__ == "__main__":
    main()
