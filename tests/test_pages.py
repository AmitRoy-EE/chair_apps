from pathlib import Path

import pytest
from streamlit.testing.v1 import AppTest

ROOT_DIR = Path(__file__).resolve().parents[1]
PAGES = sorted((ROOT_DIR / "pages").glob("*.py"))


@pytest.mark.parametrize("page", PAGES, ids=[p.name for p in PAGES])
def test_page(page, monkeypatch):
    # Pages import their apps relative to the repository root
    monkeypatch.chdir(ROOT_DIR)
    # Run the page and check that it doesn't raise any exceptions
    at = AppTest.from_file(str(page))
    at.run(timeout=30)
    assert not at.exception
