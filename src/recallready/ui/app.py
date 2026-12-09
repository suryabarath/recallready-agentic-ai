"""Present approved offline RecallReady routes for a human reviewer."""

import json
import os
from pathlib import Path
from tempfile import TemporaryDirectory

import streamlit as st
from langsmith import tracing_context

from recallready.demo import runner
from recallready.paths import DEFAULT_DEVELOPMENT_PACKAGE

DEFAULT_PACKAGE = DEFAULT_DEVELOPMENT_PACKAGE
STAGES = (
    ("A1", "Read and validate recall evidence", "a1", "status"),
    ("A2", "Compare selected inventory", "a2", "status"),
    ("A3", "Prepare review actions", "a3", "status"),
    ("A4", "Audit evidence and plan", "a4", "verdict"),
)


def _stage_value(state: dict, section: str, field: str) -> str:
    result = state.get(section)
    if result is None:
        return "Not run"
    value = result.get(field)
    return str(value or "Completed").replace("_", " ").title()


def _render_case(summary: dict, state: dict) -> None:
    recall = summary["recall_number"]
    route = summary["route"].replace("_", " ").title()
    st.markdown(f"### {recall} <span class='route-pill'>{route}</span>", unsafe_allow_html=True)
    st.caption(f"Case {summary['case_id']} · FDA event {state.get('event_id', 'not recorded')}")

    stages = st.columns(4)
    for column, (agent, description, section, field) in zip(stages, STAGES):
        with column, st.container(border=True):
            st.caption(agent)
            st.markdown(f"**{_stage_value(state, section, field)}**")
            st.caption(description)

    if state.get("status") == "human_review":
        a1 = state.get("a1") or {}
        result = a1.get("result") or {}
        facts = (result.get("base") or result).get("facts") or {}
        uncertainties = facts.get("uncertainties") or []
        a2 = state.get("a2")
        if a2 is None:
            explanation = "The workflow stopped before inventory matching because this case requires a person to review the A1 result."
        else:
            explanation = "The workflow completed its available checks and is waiting for a person to review the result."
        st.warning("Human review required", icon="👀")
        st.write(explanation)
        if uncertainties:
            st.info("A1 review note: " + " ".join(str(item) for item in uncertainties))

    if summary["route"] == "no_match":
        st.info("No matching item was found in the two synthetic inventory rows supplied for this demo case. This does not determine whether any real stock is safe.")

    a1, a2, a3, a4 = st.tabs(("Recall evidence · A1", "Inventory · A2", "Review plan · A3", "Audit · A4"))
    for tab, section, title in (
        (a1, "a1", "Validated A1 result"),
        (a2, "a2", "Inventory comparison"),
        (a3, "a3", "Suggested review actions"),
        (a4, "a4", "Audit result"),
    ):
        with tab:
            value = state.get(section)
            if value is None:
                st.info(f"{title} was not run for this case.")
            else:
                st.json(value)


def _run_demo() -> None:
    st.session_state.pop("demo_result", None)
    try:
        with (
            st.spinner("Running the local A1–A4 demo..."),
            tracing_context(enabled=False),
            TemporaryDirectory(prefix="recallready-streamlit-") as directory,
        ):
            output = Path(directory) / "demo"
            package = Path(os.environ.get("RECALLREADY_DEVELOPMENT_PACKAGE", DEFAULT_PACKAGE))
            summary = runner.create_demo(package, output, enable_a3=True, enable_a4=True)
            states = {
                item["recall_number"]: json.loads(
                    (output / item["state_file"]).read_text(encoding="utf-8")
                )
                for item in summary["cases"]
            }
            st.session_state["demo_result"] = (summary, states)
    except (OSError, ValueError) as exc:
        st.error(f"Demo could not run: {exc}")


def main() -> None:
    """Render the offline review interface."""
    st.set_page_config(page_title="RecallReady | Review demo", page_icon="🥫", layout="wide")
    st.markdown(
        """
        <style>
          .block-container {max-width: 1180px; padding-top: 2.2rem; padding-bottom: 3rem;}
          .route-pill {font-size: .78rem; padding: .25rem .65rem; border-radius: 1rem;
            background: #e8f2ff; color: #174ea6; vertical-align: middle;}
          [data-testid="stMetric"] {background: #f7f9fc; border: 1px solid #e5eaf1;
            padding: .8rem 1rem; border-radius: .7rem;}
          div[data-testid="stVerticalBlockBorderWrapper"] {background: #fff;}
        </style>
        """,
        unsafe_allow_html=True,
    )
    st.title("RecallReady")
    st.caption("FDA recall evidence → case-scoped inventory review")
    st.info("Offline demonstration · Qdrant and OpenAI responses are simulated · No live API calls", icon="🧪")
    st.warning("This is a review aid. Every outcome requires human review; a no-match result is not a stock safety determination.", icon="⚠️")

    if st.button("Run the three-case demo", type="primary", use_container_width=True):
        _run_demo()

    if "demo_result" not in st.session_state:
        st.markdown("#### What this demo shows")
        cards = st.columns(3)
        for column, heading, description in zip(
            cards,
            ("Inventory match", "No match", "Human review stop"),
            (
                "A1 validates recall evidence, then A2 finds a matching synthetic inventory row.",
                "A2 checks only the selected case inventory and finds no qualifying row.",
                "Uncertainty in A1 stops the workflow before inventory matching.",
            ),
        ):
            with column, st.container(border=True):
                st.subheader(heading)
                st.write(description)
        st.caption("Select **Run the three-case demo** to inspect the full A1–A4 results.")
    else:
        summary, states = st.session_state["demo_result"]
        cases = {item["recall_number"]: item for item in summary["cases"]}
        recalls = list(cases)
        recall = st.selectbox("Choose a demonstration case", recalls, key="selected_recall")
        _render_case(cases[recall], states[recall])
