"""Run the existing full launcher after validating the Stage 4 macOS lock."""
import hashlib
import importlib.metadata as md
from pathlib import Path
import platform
import sys

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(ROOT / "src"))

EXPECTED_RAW = "2bdad46f9a6b7eb07a5b409c1f8e432ecfebcbc35305f9381c1f7995d120174c"


def environment():
    required = ("Darwin", "arm64", "3.9.6")
    actual = (platform.system(), platform.machine(), platform.python_version())
    if actual != required:
        raise RuntimeError(f"Expected {required}; found {actual}")
    packages = {}
    for line in (HERE / "requirements-macos-arm64.lock").read_text().splitlines():
        name, version = line.split("==")
        if md.version(name) != version:
            raise RuntimeError(f"Expected {name}=={version}")
        packages[name] = version
    raw = ROOT / "data/raw/ELEC-C_20261019-070746.csv"
    if hashlib.sha256(raw.read_bytes()).hexdigest() != EXPECTED_RAW:
        raise RuntimeError("Unexpected raw source digest")
    return dict(python=sys.version, platform=platform.platform(), packages=packages)


if __name__ == "__main__":
    import run_all
    # The scientific launcher and its output contract remain the original ones.
    # The project test subprocess still exercises the original launcher entry.
    run_all.environment = environment
    run_all.main()
