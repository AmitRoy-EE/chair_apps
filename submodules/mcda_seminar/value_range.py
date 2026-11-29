import streamlit as st

from . import nav

# Spaltenaufteilung: Unterkategorie | Min | Einheit | Max | Einheit
COLS = [3, 2.5, 2, 2.5, 2]


def render():
    st.title("Value Range")

    # +/- Buttons der Zahlenfelder ausblenden, damit mehr Platz für die Zahl bleibt
    st.html("""
    <style>
    [data-testid="stNumberInputStepUp"],
    [data-testid="stNumberInputStepDown"] {
        display: none;
    }
    </style>
    """)

    # Only use goals and criteria stored by the previous pages.
    categories = [c for c in st.session_state.get("categories", []) if c["name"].strip()]
    subcategories = st.session_state.get("subcategories", {})

    rows_by_cat = {
        cat["id"]: [r for r in subcategories.get(cat["id"], []) if r["name"].strip()]
        for cat in categories
    }

    if not any(rows_by_cat.values()):
        st.warning("Add Criteria first")
        nav.link("criteria", "← Back to Criteria")
        st.stop()

    # Struktur: {unterkategorie_id: {"min": float | None, "max": float | None}}
    if "ranges" not in st.session_state:
        st.session_state.ranges = {}

    for cat in categories:
        rows = rows_by_cat[cat["id"]]
        if not rows:
            continue

        st.subheader(cat["name"])
        with st.container(border=True):
            header = st.columns(COLS)
            header[0].markdown("**Criterion**")
            header[1].markdown("**Worst Case**")
            header[3].markdown("**Best Case**")

            for row in rows:
                rng = st.session_state.ranges.setdefault(row["id"], {"min": None, "max": None})
                col_name, col_min, col_min_unit, col_max, col_max_unit = st.columns(
                    COLS, vertical_alignment="center"
                )
                col_name.markdown(row["name"])
                rng["min"] = col_min.number_input(
                    f"Minimum {row['name']}",
                    value=rng["min"],
                    key=f"range_min_{row['id']}",
                    label_visibility="collapsed",
                )
                col_min_unit.markdown(row["unit"])
                rng["max"] = col_max.number_input(
                    f"Maximum {row['name']}",
                    value=rng["max"],
                    key=f"range_max_{row['id']}",
                    label_visibility="collapsed",
                )
                col_max_unit.markdown(row["unit"])

    nav.footer()
