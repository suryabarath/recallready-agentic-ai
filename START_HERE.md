# RecallReady structured evaluator: start here

This guide describes the structured RC7 evaluator. In a release ZIP, the
release builder replaces this guide with one naming that exact archive and commit.
Use Python 3.13.x with pip/venv and a writable folder. First installation
requires package-download access; the offline demonstration requires no API keys.

## Windows PowerShell

Extract the outer ZIP into a NEW directory, then open PowerShell inside the
extracted recallready folder (the one containing run_demo.py):

    py -3.13 --version
    py -3.13 run_demo.py --verify

## macOS Terminal

Extract the outer ZIP into a NEW directory, then open Terminal inside the
extracted recallready folder:

    python3.13 --version
    python3.13 run_demo.py --verify

Before extraction, compare the ZIP SHA-256 with its adjacent .sha256 file.
Replace `ARCHIVE.zip` below with the exact ZIP filename you downloaded:
Windows: Get-FileHash .\ARCHIVE.zip -Algorithm SHA256
macOS: shasum -a 256 ARCHIVE.zip

The launcher checks supplied file hashes, creates .venv, installs the application
and UI, checks dependencies and inputs, runs the selected offline checks, and
writes outputs/run_<UTC>/run_summary.json plus logs, XML and demo states.
No activation is needed. Expected finish: OFFLINE DEMONSTRATION COMPLETED.
Expected application revision: See the built package's PACKAGE_MANIFEST.json.
Expected tests: 1170 regression, 75 development, 1 separate UI integration;
zero failures/errors/skips in those selections. The same 21 historical
full-inventory tests remain excluded and are not counted as passed.

## Open Streamlit after verification

Windows:
    .\.venv\Scripts\python.exe -m streamlit run streamlit_app.py
macOS:
    ./.venv/bin/python -m streamlit run streamlit_app.py

Open the localhost URL shown, press Run the three-case demo, and inspect all
three cases. Stop the server with Ctrl+C. The interface uses offline fixture
responses and makes no project API calls.

## Inspect results and input scope

H-0011-2027: A1 validated -> A2 matched -> A3 planned -> A4 -> human review.
F-0818-2023: A1 validated -> A2 no-match -> A3 planned -> A4 -> human review.
H-1388-2026: A1 validated with uncertainty -> human review before A2.
No-match concerns only the case's two synthetic inventory rows; it does not
establish real stock safety. Every route retains human review.

data/source/ contains the immutable FDA ZIP, read directly without extraction.
data/development/18_v1/ contains the approved cases, inventory and manifest.
These cover 18 development recalls, 72 FDA passages and 36 synthetic rows.
runtime/ holds generated live stores/usage ledgers; outputs/ holds new results.
The FDA ZIP, selected data and credentials have separate sharing policies.

verification/live_18/ contains HISTORICAL live evidence from PR9, not an RC7
live run. The final PDF, presentation and working dataset link remain team
deliverables. Automated checks do not replace a manual browser walkthrough.
See README.md and docs/STREAMLIT_RUN_GUIDE.md for development instructions.
