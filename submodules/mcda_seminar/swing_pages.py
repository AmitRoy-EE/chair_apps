"""Seiten der Swings. Sie werden in app.py je High-level objective (local) bzw. für die Branch weights registriert."""

import streamlit as st

from . import meta_swing
from . import nav
from . import swing

CAPTION = (
    "Below you see the hypothetical worst alternative, in which every attribute is at its worst "
    "level (0 points). Click “Show swing cards” to display the hypothetical alternatives in which "
    "only one attribute is improved from its worst to its best level, while all other attributes "
    "stay at their worst level. Drag the cards with the mouse into your preferred order: the "
    "improvement that would be most valuable to you goes on top and automatically receives "
    "100 points. Finally, give each remaining card points between 0 and 100: how valuable is its "
    "improvement compared with the top-ranked (100-point) one?"
)
# Overview der lokalen Gewichtung (je High-level objective)
OVERVIEW_CAPTION = (
    "Overview of the attributes of this high-level objective: what each attribute measures, its "
    "unit, and its worst and best case. Make sure the attributes and their ranges are clear "
    "before you rank the improvements on the next page."
)
# Overview der Branch-Gewichtung (über alle High-level objectives)
META_OVERVIEW_CAPTION = (
    "Overview of the attributes compared across all high-level objectives: what each attribute "
    "measures, its unit, and its worst and best case. Make sure the attributes and their ranges "
    "are clear before you rank the improvements on the next page."
)
# Zusatztext auf beiden Seiten der Branch-Gewichtung
META_CAPTION = (
    "For each high-level objective, the low-level objective that received 100 points in the "
    "local weight elicitation is compared here."
)

# Hinweis, wenn ein Swing nur eine Karte hat (local: ein Low-level objective, branch: ein High-level objective)
SINGLE_LOCAL_NOTE = (
    "„{name}“ has only one low-level objective. Its improvement automatically receives "
    "100 points, so there is nothing to rank here."
)
SINGLE_BRANCH_NOTE = (
    "There is only one high-level objective. Its improvement automatically receives "
    "100 points, so there is nothing to rank here."
)

# Je Branch-Gewichtung (Meta Swing): Platz des Low-level objectives im High-level objective und Präfix der Session-State-Schlüssel
# Studierenden-Version: nur ein Meta Swing mit dem jeweils bestbewerteten Low-level objective
META_SWINGS = {
    # name: Seitentitel, nav: kurzer Name in der Sidebar
    1: {"name": "Branch weight elicitation", "nav": "Branch weights", "prefix": "meta_swing"},
}


def _base_llos(hlo_id):
    """(High-level objective, benannte Low-level objectives) – stoppt die Seite, wenn Worst/Best Case fehlen."""
    hlo = next(h for h in st.session_state.high_level_objectives if h["id"] == hlo_id)
    llos = [llo for llo in st.session_state.low_level_objectives.get(hlo_id, []) if llo["name"].strip()]
    st.title(f"Local weight elicitation: {hlo['name']}")
    missing = swing.missing_ranges(llos)
    if missing:
        st.warning(
            f"Worst and best case are missing or equal for: {', '.join(missing)}. "
            "Fix them on the Value Range page first."
        )
        nav.footer()
        st.stop()
    if len(llos) == 1:
        st.info(SINGLE_LOCAL_NOTE.format(name=hlo["name"]))
    return hlo, llos


def base_overview(hlo_id):
    hlo, llos = _base_llos(hlo_id)
    st.subheader("Overview")
    st.caption(OVERVIEW_CAPTION)
    swing.render_overview(f"base_{hlo_id}", llos)
    nav.footer()


def base_swing(hlo_id):
    _, llos = _base_llos(hlo_id)
    st.subheader("Swing")
    st.caption(CAPTION)
    swing.render(f"base_{hlo_id}", llos, "swing_points")
    nav.footer()


def base_placeholder():
    st.title("Local weight elicitation")
    st.warning("Add Low-Level Objectives first")
    nav.footer()


def _meta_llos(rank):
    ms = META_SWINGS[rank]
    st.title(ms["name"])
    chosen_by_hlo, notes = meta_swing.pick_llos(rank)
    for kind, text in notes:
        getattr(st, kind)(text)
    llos = list(chosen_by_hlo.values())
    if not llos:
        st.warning("Rate the options in the local weight elicitation first")
        nav.footer()
        st.stop()
    st.caption(META_CAPTION)
    if len(llos) == 1:
        st.info(SINGLE_BRANCH_NOTE)
    return ms, llos


def meta_overview(rank):
    ms, llos = _meta_llos(rank)
    st.subheader("Overview")
    st.caption(META_OVERVIEW_CAPTION)
    swing.render_overview(ms["prefix"], llos)
    nav.footer()


def meta(rank):
    ms, llos = _meta_llos(rank)
    st.subheader("Swing")
    st.caption(CAPTION)
    swing.render(ms["prefix"], llos, f"{ms['prefix']}_points")
    nav.footer()
