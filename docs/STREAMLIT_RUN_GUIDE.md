# Offline Streamlit guide

Install the project with its ui extra: python -m pip install -e '.[ui]'.
Use Python 3.13 and the environment created for this checkout.
Run from the project root: python -m streamlit run streamlit_app.py.
In an evaluator extraction, use the package-local .venv Python after
run_demo.py --verify. See START_HERE.md for Windows and macOS commands.

The root entry point calls recallready.ui.app.main. The interface and CLI
share recallready.demo.runner. External responses are simulated.

The source default is data/source/RecallReady_Agent1_FDA_18_Starter.zip.
The selected development default is data/development/18_v1.
RECALLREADY_FDA_ARCHIVE and RECALLREADY_DEVELOPMENT_PACKAGE override these
for an installation outside the checkout. Set them before launching Python.
Do not put API keys into the UI.

Press Run the three-case demo and select each record. Inspect stage cards,
review notes and A1/A2/A3/A4 tabs. H-1388-2026 stops before A2; this is expected.
A failed rerun clears previous results. No-match is not stock safety clearance.
The UI is an offline representative three-case demo, not an 18-record live UI.

Automated check:
python -B -m pytest -q tests/streamlit_offline_integration_checks.py
Also inspect the exact packaged UI in a browser on both Mac and Windows.
Stop the server with Ctrl+C.
