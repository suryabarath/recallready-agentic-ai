"""Exercise the Streamlit interface with the real offline coordinator."""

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


def test_real_offline_streamlit_a1_a4_routes(deny_network):
    app = AppTest.from_file(str(ROOT / "streamlit_app.py"), default_timeout=300).run()
    assert not app.exception
    assert any("no-match" in warning.value.lower() for warning in app.warning)

    app.button[0].click().run(timeout=300)
    assert not app.exception
    assert not app.error
    assert app.selectbox[0].options == ["H-0011-2027", "F-0818-2023", "H-1388-2026"]

    routes = {
        "H-0011-2027": ("validated", "matched", "planned", "human review"),
        "F-0818-2023": ("validated", "no match", "planned", "human review"),
        "H-1388-2026": ("validated", "not run requires A1 review", "not run", "not run"),
    }
    for recall, expected in routes.items():
        app.selectbox[0].set_value(recall).run(timeout=300)
        assert not app.exception
        assert not app.error
        assert tuple(metric.value for metric in app.metric) == expected
        assert [expander.label for expander in app.expander] == [
            "A1 details", "A2 details", "A3 details", "A4 details"
        ]
        assert any("human review" in item.value.lower() for item in app.markdown)
