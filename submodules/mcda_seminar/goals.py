import uuid

import streamlit as st

from . import excel_template
from . import nav

UPLOAD_KEY = "template_upload"


def new_id():
    return uuid.uuid4().hex[:8]


def import_template():
    file = st.session_state[UPLOAD_KEY]
    if file is None:
        return
    try:
        categories, subcategories, ranges = excel_template.parse(file)
    except Exception as e:
        st.session_state.template_error = str(e)
        return
    # Alle bisherigen Eingaben verwerfen, nur die Vorlage übernehmen (Stakeholder und Navigation bleiben)
    for key in list(st.session_state):
        if key not in (UPLOAD_KEY, "stakeholder", nav.PAGE_KEY):
            del st.session_state[key]
    st.session_state.categories = categories
    st.session_state.subcategories = subcategories
    st.session_state.ranges = ranges
    st.toast(
        f"Template loaded: {len(categories)} goals, "
        f"{sum(len(rows) for rows in subcategories.values())} criteria."
    )


def add_category():
    st.session_state.categories.append({"id": new_id(), "name": ""})


def remove_category(cat_id):
    st.session_state.categories = [
        c for c in st.session_state.categories if c["id"] != cat_id
    ]
    # Zugehörige Unterkategorien ebenfalls entfernen
    st.session_state.get("subcategories", {}).pop(cat_id, None)


def render():
    st.title("High Level Goals")

    # Name der befragten Person – erscheint im Excel-Export und im Dateinamen
    st.session_state.stakeholder = st.text_input(
        "Stakeholder",
        value=st.session_state.get("stakeholder", ""),
        key="stakeholder_name",
        placeholder="Name of the stakeholder",
    )

    with st.expander("Load template from Excel", icon=":material/upload_file:"):
        st.caption(
            "Columns: High Level Goal | Criterion | Unit | Description | Worst Case | Best Case. "
            "A header row is optional. Loading a template replaces all current inputs."
        )
        st.download_button(
            "Download empty template",
            data=excel_template.template_bytes(),
            file_name="MCDA_template.xlsx",
            mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
            icon=":material/download:",
            help="Excel file with the required columns and a few example rows.",
        )
        st.file_uploader(
            "Excel template", type=["xlsx"], key=UPLOAD_KEY, on_change=import_template
        )
        if error := st.session_state.pop("template_error", None):
            st.error(f"Could not load the template: {error}")
        elif st.session_state.get(UPLOAD_KEY) is not None and "categories" in st.session_state:
            nav.link("overview", "Show overview of the loaded template →", icon=":material/account_tree:")

    if "categories" not in st.session_state:
        st.session_state.categories = [{"id": new_id(), "name": ""}]

    st.button("➕ Add High Level Goal", on_click=add_category)

    for i, cat in enumerate(st.session_state.categories):
        col_input, col_del = st.columns([8, 1], vertical_alignment="bottom")
        cat["name"] = col_input.text_input(
            f"High Level Goal {i + 1}",
            value=cat["name"],
            key=f"cat_name_{cat['id']}",
        )
        col_del.button(
            "🗑️",
            key=f"cat_del_{cat['id']}",
            on_click=remove_category,
            args=(cat["id"],),
            help="Delete Goal",
        )

    if not st.session_state.categories:
        st.info("No Goals defined yet. Click on „Add High Level Goal“.")

    nav.footer()
