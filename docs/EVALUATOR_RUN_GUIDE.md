# Structured evaluator guide

Use the root START_HERE.md for platform-specific commands.
The code package uses the same root layout as the repository: src/, tests/,
scripts/, data/, docs/, run_demo.py and streamlit_app.py.
A Git clone needs separately supplied approved inputs; an evaluator ZIP
contains the approved 18-record inputs and their checksum manifest.

Run Python 3.13 run_demo.py --verify in a fresh extracted package.
It verifies SHA256SUMS.txt, installs the application and optional UI in .venv,
checks dependencies/source identity, executes selected tests and saves new
outputs/run_<UTC>/ artifacts. Inspect run_summary.json, execution.log,
regression.xml, development.xml, ui_integration.xml, demo/summary.json
and its three complete case states.

Expected offline scope is 1170 + 75 + 1 checks, with zero failures/errors/skips.
The 21 historical full-inventory tests remain outside the selected scope.
Preserve errors and original archives if a run fails; do not edit expected
results, source evidence, manifests or assertions to make a package pass.

A package release needs its own Windows and macOS verification, checksum,
commit ID and browser inspection. Historical RC6 or PR9 evidence must remain
labelled with its original revision. The final report, slides and dataset
link are separate team deliverables.

Release tools are now tracked at scripts/release/. Build prerequisites:
the original checksum-verified v3 ZIP (historical evidence), unchanged FDA
ZIP and approved selected development input directory. The builder refuses
a dirty worktree, changed inputs and an existing output archive.
