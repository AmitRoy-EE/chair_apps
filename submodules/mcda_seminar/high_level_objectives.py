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
        hl_objectives, ll_objectives, ranges = excel_template.parse(file)
    except Exception as e:
        st.session_state.template_error = str(e)
        return
    # Alle bisherigen Eingaben verwerfen, nur die Vorlage übernehmen (Stakeholder und Navigation bleiben)
    for key in list(st.session_state):
        if key not in (UPLOAD_KEY, "stakeholder", nav.PAGE_KEY):
            del st.session_state[key]
    st.session_state.high_level_objectives = hl_objectives
    st.session_state.low_level_objectives = ll_objectives
    st.session_state.ranges = ranges
    st.toast(
        f"Template loaded: {len(hl_objectives)} high-level objectives, "
        f"{sum(len(llos) for llos in ll_objectives.values())} low-level objectives."
    )


def add_hlo():
    st.session_state.high_level_objectives.append({"id": new_id(), "name": ""})


def remove_hlo(hlo_id):
    st.session_state.high_level_objectives = [
        h for h in st.session_state.high_level_objectives if h["id"] != hlo_id
    ]
    # Zugehörige Low-level objectives ebenfalls entfernen
    st.session_state.get("low_level_objectives", {}).pop(hlo_id, None)


def render():
    st.title("High-Level Objectives")

    # Name der befragten Person – erscheint im Excel-Export und im Dateinamen
    st.session_state.stakeholder = st.text_input(
        "Stakeholder",
        value=st.session_state.get("stakeholder", ""),
        key="stakeholder_name",
        placeholder="Name of the stakeholder",
    )

    with st.expander("Load template from Excel", icon=":material/upload_file:"):
        st.caption(
            f"Columns: {' | '.join(excel_template.COLUMNS)}. "
            "The first row must contain these column names. "
            "Loading a template replaces all current inputs."
        )
        st.download_button(
            "Download empty template",
            data=excel_template.template_bytes(),
            file_name="MCDA_template.xlsx",
            mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
            icon=":material/download:",
            help="Excel file with the required column headers, ready to fill in.",
        )
        st.file_uploader(
            "Excel template", type=["xlsx"], key=UPLOAD_KEY, on_change=import_template
        )
        if error := st.session_state.pop("template_error", None):
            st.error(f"Could not load the template: {error}")
        elif st.session_state.get(UPLOAD_KEY) is not None and "high_level_objectives" in st.session_state:
            nav.link("overview", "Show overview of the loaded template →", icon=":material/account_tree:")

    if "high_level_objectives" not in st.session_state:
        st.session_state.high_level_objectives = [{"id": new_id(), "name": ""}]

    st.button("➕ Add High-Level Objective", on_click=add_hlo)

    for i, hlo in enumerate(st.session_state.high_level_objectives):
        col_input, col_del = st.columns([8, 1], vertical_alignment="bottom")
        hlo["name"] = col_input.text_input(
            f"High-Level Objective {i + 1}",
            value=hlo["name"],
            key=f"hlo_name_{hlo['id']}",
        )
        col_del.button(
            "🗑️",
            key=f"hlo_del_{hlo['id']}",
            on_click=remove_hlo,
            args=(hlo["id"],),
            help="Delete High-Level Objective",
        )

    if not st.session_state.high_level_objectives:
        st.info("No high-level objectives defined yet. Click on „Add High-Level Objective“.")

    nav.footer()
