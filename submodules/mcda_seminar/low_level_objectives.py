import uuid

import streamlit as st

from . import nav


def new_id():
    return uuid.uuid4().hex[:8]


def empty_llo():
    return {"id": new_id(), "name": "", "attribute": "", "unit": "", "description": ""}


def add_llo(hlo_id):
    st.session_state.low_level_objectives[hlo_id].append(empty_llo())


def remove_llo(hlo_id, llo_id):
    st.session_state.low_level_objectives[hlo_id] = [
        llo for llo in st.session_state.low_level_objectives[hlo_id] if llo["id"] != llo_id
    ]


def render():
    st.title("Low-Level Objectives")
    st.caption("Each low-level objective is measured by an attribute; the unit belongs to the attribute.")

    # Only use named high-level objectives from the High-Level Objectives page.
    hl_objectives = [h for h in st.session_state.get("high_level_objectives", []) if h["name"].strip()]

    if not hl_objectives:
        st.warning("Add a High-Level Objective first.")
        nav.link("high-level-objectives", "← Back to High-Level Objectives")
        st.stop()

    # Struktur: {hlo_id: [{"id", "name", "attribute", "unit", "description"}, ...]}
    if "low_level_objectives" not in st.session_state:
        st.session_state.low_level_objectives = {}

    for hlo in hl_objectives:
        st.session_state.low_level_objectives.setdefault(hlo["id"], [empty_llo()])

    for hlo in hl_objectives:
        st.subheader(hlo["name"])

        for llo in st.session_state.low_level_objectives[hlo["id"]]:
            col_name, col_attr, col_unit, col_desc, col_del = st.columns(
                [3, 3, 2, 5, 1], vertical_alignment="bottom"
            )
            llo["name"] = col_name.text_input(
                "Low-Level Objective",
                value=llo["name"],
                key=f"llo_name_{llo['id']}",
            )
            llo["attribute"] = col_attr.text_input(
                "Attribute",
                value=llo.get("attribute", ""),
                key=f"llo_attr_{llo['id']}",
                help="Measures the low-level objective",
            )
            llo["unit"] = col_unit.text_input(
                "Unit",
                value=llo["unit"],
                key=f"llo_unit_{llo['id']}",
                help="Unit of the attribute",
            )
            llo["description"] = col_desc.text_input(
                "Description",
                value=llo.get("description", ""),
                key=f"llo_desc_{llo['id']}",
                placeholder="e.g. annual annuity of the investment costs",
            )
            col_del.button(
                "🗑️",
                key=f"llo_del_{llo['id']}",
                on_click=remove_llo,
                args=(hlo["id"], llo["id"]),
                help="Delete Low-Level Objective",
            )

        st.button(
            f"➕ Add Low-Level Objective to „{hlo['name']}“",
            key=f"add_llo_{hlo['id']}",
            on_click=add_llo,
            args=(hlo["id"],),
        )
        st.divider()

    nav.footer()
