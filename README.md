# RecallReady

RecallReady investigates historical FDA food recalls against selected synthetic
retailer inventory. It combines exact evidence validation, filtered retrieval,
four bounded agents and a coordinator. Every outcome requires human review.

## Current code layout

The application lives in src/recallready/. The RC6-to-RC7 layout migration
preserved recall policies, literal identifiers, schemas and correction limits.
RC6 recovery tag: rc6-verified-pre-refactor-2026-12-05. The original RC6 backup
remains separate. Verify each evaluator ZIP by its own checksum and run results;
historical runs do not certify a newly built archive.

    run_demo.py                  Standard-library evaluator launcher
    streamlit_app.py             Thin offline UI launcher
    src/recallready/
        agent1/                  Interpretation and validation
        agent2/                  Inventory matching and stores
        agent3/                  Review-action planning
        agent4/                  Critic and audit
        coordinator/             Routing, state and bounded corrections
        contracts/               Shared strict models
        evidence/                Exact FDA source and retrieval
        demo/                    Offline runner and simulated responses
        ui/                      Streamlit presentation
        paths.py                 Checkout input defaults
    tests/                       Existing tests and test-only helpers
    scripts/                     Operator utilities
    scripts/release/             Reproducible evaluator builder and guide template
    data/                        Authorized inputs in evaluator distributions
    docs/                        Architecture, guides and historical records
    verification/                Historical run evidence in release packages
    runtime/                     Generated stores/ledgers; ignored
    outputs/                     Generated results; ignored

FDA ZIP -> source resolution/retrieval -> A1 interpretation/validation
-> case-scoped A2 inventory match -> A3 review plan -> A4 audit -> human review.
A1 uncertainty stops before A2. Errors and correction limits retain existing
unresolved/review behavior.

## Run an evaluator ZIP

Start with START_HERE.md. Use Python 3.13.x. After extracting the complete
package into a fresh writable folder:

macOS: python3.13 run_demo.py --verify
Windows: py -3.13 run_demo.py --verify

The launcher creates .venv, downloads declared dependencies and writes a new
outputs/run_<UTC>/ directory. The supported offline selections are 1170
regression, 75 development and 1 separate Streamlit integration check.
The 21 historical tests requiring the full inventory remain excluded and
are not counted as passed. Plain pytest includes those additional tests.

## Developer setup from Git

A Git clone omits approved input files. Obtain the four approved inputs from
Member 1 and place them as described in data/README.md.

macOS:
    python3.13 -m venv .venv
    .venv/bin/python -m pip install -e '.[ui]'
    .venv/bin/python -m pip check

Windows:
    py -3.13 -m venv .venv
    .\.venv\Scripts\python.exe -m pip install -e ".[ui]"
    .\.venv\Scripts\python.exe -m pip check

Use the environment's Python for subsequent commands. From the project root,
replace `python` below with `.venv/bin/python` on macOS or
`.\.venv\Scripts\python.exe` on Windows:

    python -B -m pytest -q -p no:cacheprovider --ignore=tests/test_inventory_loader.py --ignore=tests/test_inventory_store.py --ignore=tests/test_a2_agent.py --ignore=tests/test_a2_review_fixes.py
    python -B -m pytest -q -p no:cacheprovider tests/a2_development_inventory_checks.py tests/a2_development_demo_checks.py tests/streamlit_offline_integration_checks.py
    python -B -m recallready.demo.runner --enable-a3 --enable-a4 --output outputs/demo_run

Use a fresh output directory. Open summary.json and the complete case JSONs.

## Streamlit

After installing the ui extra, from the project root:

    python -m streamlit run streamlit_app.py

Open the printed localhost URL and press Run the three-case demo. Select:
H-0011-2027 (match), F-0818-2023 (no match), H-1388-2026 (review before A2).
Open the four agent tabs. Qdrant/OpenAI responses are simulated; local source
validation, SQLite, matching, planning and deterministic audit execute normally.
No-match is limited to selected inventory and does not establish stock safety.

## Optional live execution

The app does not automatically load .env. Privately configure OPENAI_API_KEY,
QDRANT_URL and QDRANT_API_KEY in the process environment. Existing collection:
recallready_fda_food_a1_v1. Preserve the existing runtime/a1_usage.sqlite ledger.

    python -B -m recallready.evidence.fda_store runtime/fda_a1.sqlite
    python -B scripts/run_live_development_18.py --recall F-1472-2024 --preflight-only --output runtime/new_preflight

Preflight sends no project API requests. Removing --preflight-only makes
potentially paid live requests; omitting --recall selects all 18 records.
Do not replace a historical ledger or recreate Qdrant to verify layout changes.
Live services, credentials and cloud state are outside the offline package.

## Build and review a release

Use scripts/release/build_candidate.py --help. It takes a checksum-verified
v3 baseline ZIP for historical evidence, the unchanged FDA ZIP and selected
development inputs. Build from a clean committed worktree, then verify the
exact resulting ZIP on Mac and Windows. Do not reuse RC6 verification claims
as proof that the refactored ZIP passed.

## Scope and limitations

18 development recalls, 72 FDA passages, 18 inventory sets and 36 synthetic
inventory rows. Source validity does not establish interpretation accuracy.
Historical live evidence retains its original application revision.
Independent held-out accuracy, stock actions and durable approval/resumption
are outside this migration. The final 5–10 page PDF, matching slides and
working dataset download link are separate submission deliverables.

Read docs/MODULE_MAP.md, docs/MODULE_RELOCATION_MAP.txt and
docs/EVALUATOR_RUN_GUIDE.md for current guidance. The
docs/PACKAGE_LAYOUT_REFACTOR.txt record and dated documents preserve historical
paths, counts and decisions.
