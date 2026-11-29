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
    assert at.title[0].value == "High Level Goals"

    # Ein Oberziel mit zwei Kriterien und Wertebereichen anlegen
    at.text_input(key=next(t.key for t in at.text_input if t.key.startswith("cat_name_"))).input("Costs").run()
    at.button(key="mcda_seminar_nav_criteria").click().run()
    assert at.title[0].value == "Criteria"
    at.button(key=next(b.key for b in at.button if b.key.startswith("add_sub_"))).click().run()
    names = [t for t in at.text_input if t.key.startswith("sub_name_")]
    names[0].input("Invest")
    names[1].input("Operation")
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
    assert "Base Swing: Costs" in titles
    assert titles[-1] == "Results"
