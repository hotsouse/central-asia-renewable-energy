Stage 4 historical comparison

The adjacent four CSVs are the release copies. The stage4_source directory is a standalone English-language historical checkout. It contains the original scientific routines, input CSVs, four frozen baseline tables required by the analysis, both historical lock files, and the original Stage 4 manifest. The Stage 3 audit tree and private protocol are retained separately by the authors. The public Stage 4 launcher verifies the retained execution inputs via public_input_sha256.json. Its numerical operations and historical baseline inputs are unchanged.

Use macOS arm64 with Python 3.9.6 and the packages in methodology_audit/stage4/requirements-macos-arm64.lock. Run from a copy of stage4_source:

  python -B methodology_audit/stage4/launch_baseline.py --output /new/baseline/directory
  python -B methodology_audit/stage4/run_stage4.py

The first command is optional. It recreates the historical baseline in a fresh directory. The second runs the retrospective analysis using the distributed frozen baseline files and writes 11 Stage 4 CSVs into methodology_audit/stage4. The original Stage 4 manifest identifies the historical revision and output checksums.
