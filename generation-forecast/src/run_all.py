"""Run the forecast, scientific validation, and publication figure export."""
import argparse
from pathlib import Path
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[1]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("--font-file", type=Path,
                      help="Path to the Times New Roman Bold font file")
    mode.add_argument("--numerical-only", action="store_true",
                      help="Run all numerical steps without exporting figures")
    args = parser.parse_args()
    if args.font_file:
        from matplotlib.ft2font import FT2Font

        font_path = args.font_file.resolve()
        if not font_path.is_file():
            parser.error(f"Font file does not exist: {font_path}")
        font = FT2Font(str(font_path))
        if (font.family_name, font.style_name) != ("Times New Roman", "Bold"):
            parser.error("Supply the Times New Roman Bold font file.")

    steps = [
        ("run_pipeline.py",),
        ("calibration.py",),
        ("boundary_sensitivity.py",),
        ("model_sensitivity.py",),
        ("check_output_tables.py",),
        ("release_summary.py",),
    ]
    if args.numerical_only:
        steps.append(("project_validation.py", "--numerical-only"))
    else:
        steps.extend([
            ("figure_3.py", "--font-file", str(font_path)),
            ("figure_s1.py", "--font-file", str(font_path)),
            ("project_validation.py",),
        ])
    for script, *arguments in steps:
        print(f"\n=== {script} ===", flush=True)
        subprocess.run(
            [sys.executable, "-B", str(ROOT / "src" / script), *arguments],
            cwd=ROOT,
            check=True,
        )


if __name__ == "__main__":
    main()
