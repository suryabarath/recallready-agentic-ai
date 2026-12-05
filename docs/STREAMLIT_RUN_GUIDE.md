# Offline Streamlit demonstration

This interface runs the same three approved fixture-backed routes as `demo.runner`.
Qdrant and OpenAI responses are simulated. Source validation, SQLite inventory
matching, coordinator routing, A3 planning and the deterministic A4 audit run
locally. Every result remains for human review. A no-match is not a stock
safety determination.

## Inputs

Place the original FDA ZIP at
`../project_reference/RecallReady_Agent1_FDA_18_Starter.zip` and the approved
selected development files under `runtime/a2_development_18_v1/` as described
in the [dataset guide](../data/README.md). The app reads these files and creates
temporary output only; it does not change the source ZIP or inventory.

For a different location, set `RECALLREADY_FDA_ARCHIVE` and
`RECALLREADY_DEVELOPMENT_PACKAGE` before launching Python. The archive
variable is read when `source.py` first imports.

## Run

From the checkout root, with Python 3.13:

```bash
python3.13 -m venv .venv
.venv/bin/python -m pip install -e '.[ui]'
.venv/bin/python -m streamlit run streamlit_app.py
```

On Windows, replace the last two `.venv/bin/python` commands with
`.venv\Scripts\python.exe`. Open the local URL printed by Streamlit. The landing page explains the three
demo routes. Press **Run the three-case demo**, choose a recall, and follow
the A1–A4 stage cards. Tabs show validated recall evidence, inventory
comparison, review plan and audit. The page explains human-review stops and
warns that no-match is not a stock safety determination.
Running again clears old results before starting; an error is shown instead
of a stale result.

No API credentials are needed for the offline interface. Do not present the
fixture-backed routes as live model results. Historical live-run evidence is
separate.

## Verify

```bash
.venv/bin/python -m pytest tests/test_streamlit_app.py -q
.venv/bin/python -m pytest tests/streamlit_offline_integration_checks.py -q
```

The second command requires the approved selected development package. It
blocks network access and runs all three routes through the real offline
coordinator. The automated AppTest checks exercise widgets and displayed
values; an actual browser walkthrough and a Windows run remain separate
release checks for a new evaluator ZIP.
