import uuid

import streamlit as st

from . import nav


def new_id():
    return uuid.uuid4().hex[:8]


def empty_row():
    return {"id": new_id(), "name": "", "unit": "", "description": ""}


def add_subcategory(cat_id):
    st.session_state.subcategories[cat_id].append(empty_row())


def remove_subcategory(cat_id, row_id):
    st.session_state.subcategories[cat_id] = [
        r for r in st.session_state.subcategories[cat_id] if r["id"] != row_id
    ]


def render():
    st.title("Criteria")

    # Only use named high level goals from the High Level Goals page.
    categories = [c for c in st.session_state.get("categories", []) if c["name"].strip()]

    if not categories:
        st.warning("Add a High Level Goal first.")
        nav.link("goals", "← Back to High Level Goals")
        st.stop()

    # Struktur: {kategorie_id: [{"id", "name", "unit", "description"}, ...]}
    if "subcategories" not in st.session_state:
        st.session_state.subcategories = {}

    for cat in categories:
        st.session_state.subcategories.setdefault(cat["id"], [empty_row()])

    for cat in categories:
        st.subheader(cat["name"])

        for row in st.session_state.subcategories[cat["id"]]:
            col_name, col_unit, col_desc, col_del = st.columns([4, 2, 6, 1], vertical_alignment="bottom")
            row["name"] = col_name.text_input(
                "Criteria",
                value=row["name"],
                key=f"sub_name_{row['id']}",
            )
            row["unit"] = col_unit.text_input(
                "Unit",
                value=row["unit"],
                key=f"sub_unit_{row['id']}",
            )
            row["description"] = col_desc.text_input(
                "Description",
                value=row.get("description", ""),
                key=f"sub_desc_{row['id']}",
                placeholder="e.g. annual annuity of the investment costs",
            )
            col_del.button(
                "🗑️",
                key=f"sub_del_{row['id']}",
                on_click=remove_subcategory,
                args=(cat["id"], row["id"]),
                help="Delete Criterion",
            )

        st.button(
            f"➕ Add Criteria to „{cat['name']}“",
            key=f"add_sub_{cat['id']}",
            on_click=add_subcategory,
            args=(cat["id"],),
        )
        st.divider()

    nav.footer()
