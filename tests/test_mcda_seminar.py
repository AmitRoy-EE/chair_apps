"""Klickt einmal durch alle Unterseiten der MCDA-Seminar-App."""

from pathlib import Path

from streamlit.testing.v1 import AppTest

ROOT_DIR = Path(__file__).resolve().parents[1]
PAGE = str(ROOT_DIR / "pages" / "4_MCDA_Seminar.py")


def _nav_buttons(at):
    return [b for b in at.sidebar.button if b.key.startswith("mcda_seminar_nav_")]


def test_mcda_seminar_walkthrough(monkeypatch):
    monkeypatch.chdir(ROOT_DIR)
    at = AppTest.from_file(PAGE)
    at.run(timeout=30)
    assert not at.exception
    assert at.title[0].value == "High-Level Objectives"

    # Ein High-level objective mit zwei Low-level objectives und Wertebereichen anlegen
    at.text_input(key=next(t.key for t in at.text_input if t.key.startswith("hlo_name_"))).input("Costs").run()
    at.button(key="mcda_seminar_nav_low-level-objectives").click().run()
    assert at.title[0].value == "Low-Level Objectives"
    at.button(key=next(b.key for b in at.button if b.key.startswith("add_llo_"))).click().run()
    names = [t for t in at.text_input if t.key.startswith("llo_name_")]
    names[0].input("Invest")
    names[1].input("Operation")
    attributes = [t for t in at.text_input if t.key.startswith("llo_attr_")]
    attributes[0].input("Investment costs")
    at.run()

    at.button(key="mcda_seminar_nav_value-range").click().run()
    assert at.title[0].value == "Value Range"
    for ni, value in zip(at.number_input, [100, 10, 50, 5]):
        ni.set_value(value)
    at.run()

    # Alle Unterseiten (inkl. der dynamisch erzeugten Swing-Seiten) öffnen
    titles = []
    for key in [b.key for b in _nav_buttons(at)]:
        at.button(key=key).click().run(timeout=30)
        assert not at.exception, key
        titles.append(at.title[0].value)
    assert "Local weight elicitation: Costs" in titles
    assert titles[-1] == "Results"


def test_excel_template_roundtrip():
    """Die Vorlage enthält nur die Kopfzeile; ausgefüllt lässt sie sich wieder einlesen, inkl. Attribut."""
    import io
    import sys

    import pandas as pd
    import pytest

    sys.path.insert(0, str(ROOT_DIR))
    from submodules.mcda_seminar import excel_template

    empty = pd.read_excel(io.BytesIO(excel_template.template_bytes()))
    assert list(empty.columns) == excel_template.COLUMNS
    assert empty.empty
    with pytest.raises(ValueError):
        excel_template.parse(io.BytesIO(excel_template.template_bytes()))

    rows = [
        ["Relaxing", "travel", "travel_stress", "scale_stress", "1 = no stress", 10, 1],
        [None, "no_work", "housework", "hrs_work/day", "", 5, 0],
    ]
    hl, ll, ranges = excel_template.parse(io.BytesIO(excel_template.template_bytes(rows)))
    assert [h["name"] for h in hl] == ["Relaxing"]
    first, second = ll[hl[0]["id"]]
    assert (first["name"], first["attribute"], first["unit"]) == ("travel", "travel_stress", "scale_stress")
    assert second["name"] == "no_work"
    assert ranges[first["id"]] == {"min": 10.0, "max": 1.0}


def _top_points_script(ROOT):
    import sys

    import streamlit as st

    sys.path.insert(0, ROOT)
    from submodules.mcda_seminar import swing

    st.session_state.rankings = {"s": ["a", "b", "c"]}
    pts = st.session_state.setdefault("pts", {})
    swing._sync_top("s", "pts")
    st.session_state.after_start = dict(pts)
    # Oberste Karte angeklickt -> 100 Punkte
    st.session_state.swing_active = {"s": ["a"]}
    swing._sync_top("s", "pts")
    st.session_state.after_click = dict(pts)
    # Nicht angeklickte Karte "b" rutscht nach oben -> "a" verliert die 100, "b" bekommt keine
    swing._apply_ranking("s", ["b", "a", "c"], "pts")
    swing._sync_top("s", "pts")
    st.session_state.after_move = dict(pts)


def test_top_card_gets_100_only_after_click():
    """Die 100 Punkte erscheinen erst, wenn die oberste Karte angeklickt bzw. gezogen wurde."""
    at = AppTest.from_function(_top_points_script, kwargs={"ROOT": str(ROOT_DIR)})
    at.run()
    assert not at.exception
    assert at.session_state.after_start == {}
    assert at.session_state.after_click == {"a": 100}
    assert at.session_state.after_move == {}


def _single_card_script(ROOT):
    import sys

    import streamlit as st

    sys.path.insert(0, ROOT)
    from submodules.mcda_seminar import swing

    st.session_state.rankings = {"s": ["a"]}
    pts = st.session_state.setdefault("pts", {})
    swing._sync_top("s", "pts")
    st.session_state.result = dict(pts)


def test_single_card_gets_100_immediately():
    """Nur eine Karte: nichts zu wählen, die 100 Punkte stehen sofort."""
    at = AppTest.from_function(_single_card_script, kwargs={"ROOT": str(ROOT_DIR)})
    at.run()
    assert not at.exception
    assert at.session_state.result == {"a": 100}


def test_equal_worst_and_best_case_is_invalid():
    """Gleicher Worst und Best Case: keine Verbesserung, der Wertebereich gilt als ungültig."""
    import sys

    sys.path.insert(0, str(ROOT_DIR))
    from submodules.mcda_seminar import swing

    assert swing.valid_range({"min": 0, "max": 8})
    assert swing.valid_range({"min": 10, "max": 1})
    assert not swing.valid_range({"min": 5, "max": 5})
    assert not swing.valid_range({"min": None, "max": 5})
    assert not swing.valid_range(None)
