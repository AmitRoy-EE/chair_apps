"""Seiten der Swings. Sie werden in app.py je Oberziel bzw. Meta Swing registriert."""

import streamlit as st

from . import meta_swing
from . import nav
from . import swing

CAPTION = (
    "Start from the base case, where every criterion is at its worst case. Show the swing "
    "options, click them to look at them closely and drag them with your mouse to rank them: "
    "the option you would most like to swing from its worst to its best case goes on top and "
    "automatically gets 100 points, the base case has 0 points. Then give every other option "
    "points between 0 and 100: how much is its swing worth compared to the top-ranked one?"
)
OVERVIEW_CAPTION = (
    "Best and worst case of every criterion in this swing. Look at the ranges before you "
    "rank the swing options on the next page."
)

# Je Meta Swing: Platz des Kriteriums im Oberziel und Präfix der Session-State-Schlüssel
# Studierenden-Version: nur ein Meta Swing mit dem jeweils bestbewerteten Kriterium
META_SWINGS = {
    1: {"name": "Meta Swing", "prefix": "meta_swing", "place": "most"},
}


def _base_rows(cat_id):
    """(Oberziel, benannte Kriterien) – stoppt die Seite, wenn Worst/Best Case fehlen."""
    cat = next(c for c in st.session_state.categories if c["id"] == cat_id)
    rows = [r for r in st.session_state.subcategories.get(cat_id, []) if r["name"].strip()]
    st.title(f"Base Swing: {cat['name']}")
    missing = swing.missing_ranges(rows)
    if missing:
        st.warning(f"Missing worst/best case for: {', '.join(missing)}")
        nav.footer()
        st.stop()
    return cat, rows


def base_overview(cat_id):
    cat, rows = _base_rows(cat_id)
    st.subheader("Overview")
    st.caption(OVERVIEW_CAPTION)
    swing.render_overview(f"base_{cat_id}", rows, cat["name"])
    nav.footer()


def base_swing(cat_id):
    _, rows = _base_rows(cat_id)
    st.subheader("Swing")
    st.caption(CAPTION)
    swing.render(f"base_{cat_id}", rows, "swing_points")
    nav.footer()


def base_placeholder():
    st.title("Base Swing")
    st.warning("Add Criteria first")
    nav.footer()


def _meta_rows(rank):
    ms = META_SWINGS[rank]
    st.title(ms["name"])
    chosen_by_cat, notes = meta_swing.pick_criteria(rank)
    for kind, text in notes:
        getattr(st, kind)(text)
    rows = list(chosen_by_cat.values())
    if not rows:
        st.warning("Rate the Base Swing options first")
        nav.footer()
        st.stop()
    st.caption(
        f"For each high level goal, the criterion with the {ms['place']} points "
        "in the Base Swing is compared here."
    )
    return ms, rows


def meta_overview(rank):
    ms, rows = _meta_rows(rank)
    st.subheader("Overview")
    st.caption(OVERVIEW_CAPTION)
    swing.render_overview(ms["prefix"], rows, ms["name"])
    nav.footer()


def meta(rank):
    ms, rows = _meta_rows(rank)
    st.subheader("Swing")
    st.caption(CAPTION)
    swing.render(ms["prefix"], rows, f"{ms['prefix']}_points")
    nav.footer()
