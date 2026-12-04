"""Exercise the polished Streamlit interface through real offline routes."""

import socket
from pathlib import Path

import pytest
from streamlit.testing.v1 import AppTest


ROOT = Path(__file__).resolve().parents[1]


@pytest.fixture
def deny_network(monkeypatch):
    def blocked(*args, **kwargs):
        raise AssertionError("Unexpected network access in the offline demo")

    monkeypatch.setattr(socket.socket, "connect", blocked)
    monkeypatch.setattr(socket.socket, "connect_ex", blocked)
    monkeypatch.setattr(socket, "create_connection", blocked)
    monkeypatch.setattr(socket, "getaddrinfo", blocked)


def test_real_offline_streamlit_routes_and_case_summaries(deny_network):
    app = AppTest.from_file(str(ROOT / "streamlit_app.py"), default_timeout=300).run()
    assert not app.exception
    assert any("offline demonstration" in item.value.lower() for item in app.info)
    assert len(app.columns) >= 3

    app.button[0].click().run(timeout=300)
    assert not app.exception
    assert not app.error
    assert app.selectbox[0].options == [
        "H-0011-2027", "F-0818-2023", "H-1388-2026"
    ]

    routes = {
        "H-0011-2027": ("matched", "Inventory match"),
        "F-0818-2023": ("no_match", "No match"),
        "H-1388-2026": ("human_review", "Human review stop"),
    }
    for recall, (route, _) in routes.items():
        app.selectbox[0].set_value(recall).run(timeout=300)
        assert not app.exception
        assert not app.error
        assert app.selectbox[0].value == recall
        assert len(app.tabs) == 4
        assert any("human review required" in item.value.lower() for item in app.warning)
        if route == "no_match":
            assert any("does not determine whether any real stock is safe" in item.value.lower()
                       for item in app.info)
        if route == "human_review":
            assert any("stopped before inventory matching" in item.value.lower()
                       for item in app.markdown)
