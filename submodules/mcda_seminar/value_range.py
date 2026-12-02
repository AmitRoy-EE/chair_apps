import streamlit as st

from . import nav

# Spaltenaufteilung: Low-level objective (Attribut) | Min | Einheit | Max | Einheit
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

    st.caption("Worst and best case of the attribute that measures each low-level objective.")

    # Only use high-level and low-level objectives stored by the previous pages.
    hl_objectives = [h for h in st.session_state.get("high_level_objectives", []) if h["name"].strip()]
    ll_objectives = st.session_state.get("low_level_objectives", {})

    llos_by_hlo = {
        hlo["id"]: [llo for llo in ll_objectives.get(hlo["id"], []) if llo["name"].strip()]
        for hlo in hl_objectives
    }

    if not any(llos_by_hlo.values()):
        st.warning("Add Low-Level Objectives first")
        nav.link("low-level-objectives", "← Back to Low-Level Objectives")
        st.stop()

    # Struktur: {llo_id: {"min": float | None, "max": float | None}}
    if "ranges" not in st.session_state:
        st.session_state.ranges = {}

    for hlo in hl_objectives:
        llos = llos_by_hlo[hlo["id"]]
        if not llos:
            continue

        st.subheader(hlo["name"])
        with st.container(border=True):
            header = st.columns(COLS)
            header[0].markdown("**Low-Level Objective** · Attribute")
            header[1].markdown("**Worst Case**")
            header[3].markdown("**Best Case**")

            for llo in llos:
                rng = st.session_state.ranges.setdefault(llo["id"], {"min": None, "max": None})
                col_name, col_min, col_min_unit, col_max, col_max_unit = st.columns(
                    COLS, vertical_alignment="center"
                )
                attribute = llo.get("attribute", "").strip()
                col_name.markdown(f"{llo['name']}  \n:gray[{attribute}]" if attribute else llo["name"])
                rng["min"] = col_min.number_input(
                    f"Minimum {llo['name']}",
                    value=rng["min"],
                    key=f"range_min_{llo['id']}",
                    label_visibility="collapsed",
                )
                col_min_unit.markdown(llo["unit"])
                rng["max"] = col_max.number_input(
                    f"Maximum {llo['name']}",
                    value=rng["max"],
                    key=f"range_max_{llo['id']}",
                    label_visibility="collapsed",
                )
                col_max_unit.markdown(llo["unit"])
                if rng["min"] is not None and rng["min"] == rng["max"]:
                    st.error(
                        f"Worst and best case of „{llo['name']}“ must differ — otherwise there is "
                        "no improvement to rate.",
                        icon=":material/error:",
                    )

    nav.footer()
