# Module map

The application is installed from src/recallready/. See
[the relocation map](MODULE_RELOCATION_MAP.txt) for every RC6 filename.

| Package | Responsibility |
|---|---|
| agent1 | Interpretation, A1 validation, review approvals, traces and diagnostics |
| agent2 | Selected inventory loading, SQLite access and deterministic matching |
| agent3 | Deterministic review-action planning |
| agent4 | Deterministic checks and bounded semantic critic |
| coordinator | Routing, case state validation and bounded corrections |
| contracts | Shared strict models; agent-specific types remain with their owners |
| evidence | Exact FDA source, citations, FDA SQLite and filtered retrieval |
| demo | Shared offline runner and labelled simulated responses |
| ui | Streamlit presentation; root streamlit_app.py is a thin entry point |
| paths.py | Default checkout input paths; external installations supply paths |

Dependency flow: entry points -> demo/coordinator -> agent implementations and
their existing contracts -> evidence/stores/shared models. Some agent output
types remain in their agent modules; this migration preserves that design.

Root run_demo.py bootstraps verification using standard Python. Scripts are
operator utilities, not importable application modules. Tests retain their
existing assertions and default import mode because test-only helper imports
rely on it. Application imports use the installed recallready package.

Small demo resources ship inside recallready.demo. Approved external input
files go under data/ only in authorized evaluator distributions. Generated
stores, usage ledgers and results are not source code.

Older dated documentation describes its original revision and filenames.
Use README.md, START_HERE.md and the relocation map for the structured release.
