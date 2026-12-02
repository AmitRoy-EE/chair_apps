"""Einstieg der MCDA-Seminar-App: Seiten je nach angelegten High-level objectives aufbauen und anzeigen."""

from functools import partial

import streamlit as st

from . import high_level_objectives, low_level_objectives, overview, results, swing_pages, value_range
from .nav import Page
from . import nav


def build_pages():
    """{Abschnitt: [Seite, ...]} – Local weight elicitation mit eigenen Seiten je High-level objective."""
    hl_objectives = [h for h in st.session_state.get("high_level_objectives", []) if h["name"].strip()]
    ll_objectives = st.session_state.get("low_level_objectives", {})

    base_pages = []
    for hlo in hl_objectives:
        if not any(llo["name"].strip() for llo in ll_objectives.get(hlo["id"], [])):
            continue
        base_pages += [
            Page(
                f"base-swing-{hlo['id']}-overview",
                f"{hlo['name']}: Overview",
                ":material/table_chart:",
                partial(swing_pages.base_overview, hlo["id"]),
            ),
            Page(
                f"base-swing-{hlo['id']}",
                f"{hlo['name']}: Swing",
                ":material/swap_vert:",
                partial(swing_pages.base_swing, hlo["id"]),
            ),
        ]
    if not base_pages:
        base_pages = [
            Page("base-swing", "Local weight elicitation", ":material/swap_vert:", swing_pages.base_placeholder)
        ]

    meta_pages = []
    for rank, ms in swing_pages.META_SWINGS.items():
        meta_pages += [
            Page(
                f"meta-swing-{rank}-overview",
                f"{ms['nav']}: Overview",
                ":material/table_chart:",
                partial(swing_pages.meta_overview, rank),
            ),
            Page(
                f"meta-swing-{rank}",
                f"{ms['nav']}: Swing",
                ":material/swap_vert:",
                partial(swing_pages.meta, rank),
            ),
        ]

    return {
        "Setup": [
            Page("high-level-objectives", "High-Level Objectives", ":material/category:", high_level_objectives.render),
            Page("low-level-objectives", "Low-Level Objectives", ":material/list:", low_level_objectives.render),
            Page("value-range", "Value Range", ":material/straighten:", value_range.render),
            Page("overview", "Overview", ":material/account_tree:", overview.render),
        ],
        "Local weight elicitation": base_pages,
        "Global weight elicitation": meta_pages,
        "Results": [Page("results", "Results", ":material/balance:", results.render)],
    }


def run():
    st.set_page_config(page_title="MCDA Seminar", page_icon="⚖️", layout="wide")
    sections = build_pages()
    page = nav.set_pages(sections)
    nav.sidebar(sections)
    page.render()
