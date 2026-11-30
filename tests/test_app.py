"""Headless UI tests: every page renders in both languages, and inputs survive a language switch."""
from pathlib import Path

import pytest
from streamlit.testing.v1 import AppTest

APP = str(Path(__file__).resolve().parent.parent / "app.py")
PAGES = ["home", "recommend", "yield", "insights", "models", "about"]


@pytest.mark.parametrize("lang", ["en", "hi"])
@pytest.mark.parametrize("page", PAGES)
def test_page_renders(page, lang):
    at = AppTest.from_file(APP, default_timeout=180)
    at.session_state["lang"] = lang
    at.session_state["v::page"] = page
    at.run()
    assert not at.exception, [e.value for e in at.exception]


def test_inputs_survive_language_switch():
    at = AppTest.from_file(APP, default_timeout=180)
    at.session_state["v::page"] = "recommend"
    at.run()
    at.selectbox(key="w::r_district::en").set_value("Agra")
    at.radio(key="w::r_season::en").set_value("Rabi")
    at.number_input(key="w::r_area::en").set_value(5.0)
    at.run()
    at.radio(key="lang").set_value("hi")
    at.run()
    assert not at.exception
    assert at.selectbox(key="w::r_district::hi").value == "Agra"
    assert at.radio(key="w::r_season::hi").value == "Rabi"
    assert at.number_input(key="w::r_area::hi").value == 5.0
    assert "आगरा" in at.subheader[0].value
