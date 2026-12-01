"""Rebuild scenario tables and figures, then run the regression suite."""
from pathlib import Path
import subprocess
import sys


def main():
    root = Path(__file__).resolve().parents[1]
    subprocess.run([sys.executable, "-B", "src/build.py"], cwd=root, check=True)
    subprocess.run(
        [sys.executable, "-B", "-m", "unittest", "discover", "-s", "tests", "-v"],
        cwd=root,
        check=True,
    )


if __name__ == "__main__":
    main()
