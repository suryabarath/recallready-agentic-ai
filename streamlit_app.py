"""Display the approved offline RecallReady coordinator routes."""

import json
import os
from pathlib import Path
from tempfile import TemporaryDirectory

from langsmith import tracing_context
import streamlit as st

from demo.runner import create_demo


ROOT = Path(__file__).resolve().parent
DEFAULT_PACKAGE = ROOT / "runtime" / "a2_development_18_v1"


def offline_demo() -> None:
    st.info("Qdrant and OpenAI responses are simulated from reviewed fixtures. No live calls are made.")
    st.write("Run an inventory match, a no-match, and an early human-review case.")
    if st.button("Run offline demo", type="primary"):
        st.session_state.pop("demo_result", None)
        try:
            with st.spinner("Running the local A1–A4 demo..."), tracing_context(enabled=False):
                with TemporaryDirectory(prefix="recallready-streamlit-") as directory:
                    output = Path(directory) / "demo"
                    package = Path(os.environ.get("RECALLREADY_DEVELOPMENT_PACKAGE", DEFAULT_PACKAGE))
                    summary = create_demo(package, output, enable_a3=True, enable_a4=True)
                    states = {
                        item["recall_number"]: json.loads(
                            (output / item["state_file"]).read_text(encoding="utf-8")
                        )
                        for item in summary["cases"]
                    }
                    st.session_state["demo_result"] = (summary, states)
        except (OSError, ValueError) as exc:
            st.error(f"Offline demo failed: {exc}")

    if "demo_result" not in st.session_state:
        return
    summary, states = st.session_state["demo_result"]
    cases = {item["recall_number"]: item for item in summary["cases"]}
    recall = st.selectbox("Development case", list(cases))
    case = cases[recall]
    state = states[recall]
    st.subheader(f"{recall} — {case['route'].replace('_', ' ')}")
    for column, label, value in zip(
        st.columns(4), ("A1", "A2", "A3", "A4"),
        (case["a1_status"], case["a2_status"], case["a3_status"], case["a4_verdict"]),
    ):
        column.metric(label, value.replace("_", " "))
    st.write(f"Case status: **{case['case_status'].replace('_', ' ')}**")
    if state.get("review_reason"):
        st.write(f"Review reason: {state['review_reason']}")
    for agent in ("a1", "a2", "a3", "a4"):
        with st.expander(f"{agent.upper()} details"):
            if state.get(agent) is None:
                st.write("Not run for this case.")
            else:
                st.json(state[agent])


st.set_page_config(page_title="RecallReady development demo", layout="wide")
st.title("RecallReady: development review demo")
st.warning("Every outcome requires human review. No-match does not mean stock is safe.")
offline_demo()
