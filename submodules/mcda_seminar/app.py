"""Einstieg der MCDA-Seminar-App: Seiten je nach angelegten Oberzielen aufbauen und anzeigen."""

from functools import partial

import streamlit as st

from . import criteria, goals, overview, results, swing_pages, value_range
from .nav import Page
from . import nav


def build_pages():
    """{Abschnitt: [Seite, ...]} – Base Swing mit eigenen Seiten je Oberziel."""
    categories = [c for c in st.session_state.get("categories", []) if c["name"].strip()]
    subcategories = st.session_state.get("subcategories", {})

    base_pages = []
    for cat in categories:
        if not any(r["name"].strip() for r in subcategories.get(cat["id"], [])):
            continue
        base_pages += [
            Page(
                f"base-swing-{cat['id']}-overview",
                f"{cat['name']}: Overview",
                ":material/table_chart:",
                partial(swing_pages.base_overview, cat["id"]),
            ),
            Page(
                f"base-swing-{cat['id']}",
                f"{cat['name']}: Swing",
                ":material/swap_vert:",
                partial(swing_pages.base_swing, cat["id"]),
            ),
        ]
    if not base_pages:
        base_pages = [
            Page("base-swing", "Base Swing", ":material/swap_vert:", swing_pages.base_placeholder)
        ]

    meta_pages = []
    for rank, ms in swing_pages.META_SWINGS.items():
        meta_pages += [
            Page(
                f"meta-swing-{rank}-overview",
                f"{ms['name']}: Overview",
                ":material/table_chart:",
                partial(swing_pages.meta_overview, rank),
            ),
            Page(
                f"meta-swing-{rank}",
                f"{ms['name']}: Swing",
                ":material/swap_vert:",
                partial(swing_pages.meta, rank),
            ),
        ]

    return {
        "Setup": [
            Page("goals", "High Level Goals", ":material/category:", goals.render),
            Page("criteria", "Criteria", ":material/list:", criteria.render),
            Page("value-range", "Value Range", ":material/straighten:", value_range.render),
            Page("overview", "Overview", ":material/account_tree:", overview.render),
        ],
        "Base Swing": base_pages,
        "Meta Swing": meta_pages,
        "Results": [Page("results", "Results", ":material/balance:", results.render)],
    }


def run():
    st.set_page_config(page_title="MCDA Seminar", page_icon="⚖️", layout="wide")
    sections = build_pages()
    page = nav.set_pages(sections)
    nav.sidebar(sections)
    page.render()
