import streamlit as st

from . import swing


def rated_llos_by_hlo():
    """{hlo_id: [low-level objective, ...]} – benannte Low-level objectives mit Worst/Best Case je benanntem High-level objective."""
    # Only use high-level objectives, low-level objectives and ranges stored by the previous pages.
    hl_objectives = [h for h in st.session_state.get("high_level_objectives", []) if h["name"].strip()]
    ll_objectives = st.session_state.get("low_level_objectives", {})
    ranges = st.session_state.get("ranges", {})

    def has_range(llo):
        return swing.valid_range(ranges.get(llo["id"]))

    return {
        hlo["id"]: [
            llo for llo in ll_objectives.get(hlo["id"], [])
            if llo["name"].strip() and has_range(llo)
        ]
        for hlo in hl_objectives
    }


def pick_llos(rank):
    """Low-level objective auf Platz `rank` (1 = meiste Punkte) nach Base-Swing-Punkten je High-level objective.

    Bei Punktgleichstand entscheidet das Ranking des Base Swings.
    Gibt ({hlo_id: low-level objective}, [(art, text), ...]) zurück; art ist "warning" oder "info".
    """
    hl_objectives = [h for h in st.session_state.get("high_level_objectives", []) if h["name"].strip()]
    swing_points = st.session_state.get("swing_points", {})
    llos_by_hlo = rated_llos_by_hlo()

    chosen_by_hlo = {}
    notes = []
    for hlo in hl_objectives:
        hlo_llos = llos_by_hlo[hlo["id"]]
        if not hlo_llos:
            continue
        position = {lid: i for i, lid in enumerate(swing.ranking(f"base_{hlo['id']}", hlo_llos))}
        ranked = sorted(
            hlo_llos, key=lambda llo: (-swing_points.get(llo["id"], 0), position[llo["id"]])
        )
        if len(ranked) < rank:
            notes.append(("warning", f"„{hlo['name']}“ has fewer than {rank} low-level objectives."))
            continue
        chosen = ranked[rank - 1]
        chosen_points = swing_points.get(chosen["id"], 0)
        if chosen_points == 0:
            notes.append(("warning", f"No swing points assigned for „{hlo['name']}“ yet."))
            continue
        tied = [llo["name"] for llo in ranked if swing_points.get(llo["id"], 0) == chosen_points]
        if len(tied) > 1:
            notes.append((
                "info",
                f"Tie in „{hlo['name']}“ between {', '.join(tied)} — using {chosen['name']} (higher in your ranking).",
            ))
        chosen_by_hlo[hlo["id"]] = chosen
    return chosen_by_hlo, notes
