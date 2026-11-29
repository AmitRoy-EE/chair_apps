from pathlib import Path

from streamlit.testing.v1 import AppTest

ROOT_DIR = Path(__file__).resolve().parents[1]


def test_app_home_page():
    # Run the app and check that it doesn't raise any exceptions
    at = AppTest.from_file(str(ROOT_DIR / "Home.py"))
    at.run(timeout=10)
    assert not at.exception
