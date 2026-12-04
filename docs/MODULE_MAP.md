# Module ownership and code flow

The 26 application modules use the existing flat layout because their imports
and verified evaluator data paths are coupled to that layout. The distribution
metadata in `pyproject.toml` makes those modules installable without moving
their implementations. This layout is intentional for the current submission
candidate; a later package migration can be reviewed separately.

| Area | Application modules | Responsibility |
|---|---|---|
| Agent 1 | `source.py`, `citations.py`, `validation.py`, `fda_store.py`, `embedding_inputs.py`, `qdrant_a1.py`, `interpreter.py`, `group_c_contract.py`, `group_c_interpreter.py`, `reviews.py`, `a1_run.py`, `a1_service.py`, `a1_trace.py`, `a1_diagnostics.py` | Retrieve and validate source-grounded recall facts. |
| Agent 2 | `inventory_loader.py`, `inventory_store.py`, `inventory_match.py`, `a2_agent.py`, `development_inventory.py` | Compare validated recall scope with case-scoped synthetic inventory. |
| Agent 3 | `a3_agent.py` | Produce deterministic actions for human review. |
| Agent 4 | `a4_checks.py`, `a4_agent.py` | Audit the plan and evidence. |
| Coordinator and contracts | `coordinator.py`, `case_state.py`, `corrections.py`, `models.py` | Route stages, validate shared state, and bound corrections. |
| Offline demonstration | `demo/runner.py`, `demo/offline_fixtures.py`, `streamlit_app.py` | Run three labelled fixture-backed routes through the real local workflow and optional UI. |

`tests/` contains assertions and compatibility entry points.
`scripts/` contains preparation and live development utilities.
`docs/` contains contracts, verification records and guides.
`data/` documents access to approved inputs.
`runtime/` holds generated databases, selected development inputs and results
and is excluded from Git. The original FDA source ZIP is a sibling under
`project_reference/`; it remains immutable.

For the current evaluator ZIP, run the package root `run_demo.py --verify`
as documented in `START_HERE.md`. A Git checkout can install the same
application modules with `python -m pip install -e .`. This installed module
check does not replace the evaluator ZIP's full offline verification.

For a wheel installation outside this checkout, set `RECALLREADY_FDA_ARCHIVE`
to the original FDA ZIP before starting Python, and supply the selected
development package with `--development-package`. The optional
`RECALLREADY_INVENTORY_JSON` variable locates the full synthetic inventory
for its separate loader CLI. The evaluator ZIP launcher supplies its own
expected layout and does not require these settings.

The packaged `demo/group_a_review_examples.json` is a byte-identical copy
of the reviewed example file in `docs/`; the wheel build check compares them.
