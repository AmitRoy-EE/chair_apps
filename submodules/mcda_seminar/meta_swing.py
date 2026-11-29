import streamlit as st

from . import swing


def rated_rows_by_cat():
    """{kategorie_id: [unterkategorie, ...]} – benannte Kriterien mit Worst/Best Case je benanntem Oberziel."""
    # Only use goals, criteria and ranges stored by the previous pages.
    categories = [c for c in st.session_state.get("categories", []) if c["name"].strip()]
    subcategories = st.session_state.get("subcategories", {})
    ranges = st.session_state.get("ranges", {})

    def has_range(row):
        rng = ranges.get(row["id"], {})
        return rng.get("min") is not None and rng.get("max") is not None

    return {
        cat["id"]: [
            r for r in subcategories.get(cat["id"], [])
            if r["name"].strip() and has_range(r)
        ]
        for cat in categories
    }


def pick_criteria(rank):
    """Kriterium auf Platz `rank` (1 = meiste Punkte) nach Base-Swing-Punkten je Oberziel.

    Bei Punktgleichstand entscheidet das Ranking des Base Swings.
    Gibt ({kategorie_id: unterkategorie}, [(art, text), ...]) zurück; art ist "warning" oder "info".
    """
    categories = [c for c in st.session_state.get("categories", []) if c["name"].strip()]
    swing_points = st.session_state.get("swing_points", {})
    rows_by_cat = rated_rows_by_cat()

    chosen_by_cat = {}
    notes = []
    for cat in categories:
        cat_rows = rows_by_cat[cat["id"]]
        if not cat_rows:
            continue
        position = {cid: i for i, cid in enumerate(swing.ranking(f"base_{cat['id']}", cat_rows))}
        ranked = sorted(
            cat_rows, key=lambda r: (-swing_points.get(r["id"], 0), position[r["id"]])
        )
        if len(ranked) < rank:
            notes.append(("warning", f"„{cat['name']}“ has fewer than {rank} criteria."))
            continue
        chosen = ranked[rank - 1]
        chosen_points = swing_points.get(chosen["id"], 0)
        if chosen_points == 0:
            notes.append(("warning", f"No swing points assigned for „{cat['name']}“ yet."))
            continue
        tied = [r["name"] for r in ranked if swing_points.get(r["id"], 0) == chosen_points]
        if len(tied) > 1:
            notes.append((
                "info",
                f"Tie in „{cat['name']}“ between {', '.join(tied)} — using {chosen['name']} (higher in your ranking).",
            ))
        chosen_by_cat[cat["id"]] = chosen
    return chosen_by_cat, notes
