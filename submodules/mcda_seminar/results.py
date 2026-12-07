import io
import re

import pandas as pd
import streamlit as st

from . import meta_swing
from . import nav


def render():
    st.title("Results")
    if stakeholder := st.session_state.get("stakeholder", "").strip():
        st.markdown(f"**Stakeholder:** {stakeholder}")
    st.caption(
        "Points from the local weight elicitation for every low-level objective and from the branch weight elicitation for the "
        "low-level objective that represents its high-level objective. Use them to calculate the weights yourself."
    )

    hl_objectives = [h for h in st.session_state.get("high_level_objectives", []) if h["name"].strip()]
    swing_points = st.session_state.get("swing_points", {})
    meta_points = st.session_state.get("meta_swing_points", {})
    llos_by_hlo = meta_swing.rated_llos_by_hlo()

    if not any(llos_by_hlo.values()):
        st.warning("Rate the options in the local weight elicitation first")
        nav.footer()
        st.stop()

    # Low-level objective je High-level objective, das im Meta Swing verglichen wurde
    chosen_by_hlo, _ = meta_swing.pick_llos(1)
    if not meta_points:
        st.warning("No points assigned in the branch weight elicitation yet.")

    column_config = {
        "hlo": st.column_config.TextColumn("High-Level Objective"),
        "llo": st.column_config.TextColumn("Low-Level Objective"),
        "attribute": st.column_config.TextColumn("Attribute"),
        "unit": st.column_config.TextColumn("Unit"),
        "points": st.column_config.NumberColumn("Local Swing Points"),
        "meta_points": st.column_config.NumberColumn("Branch Swing Points"),
    }

    tables = []
    for hlo in hl_objectives:
        llos = llos_by_hlo[hlo["id"]]
        if not llos:
            continue

        st.subheader(hlo["name"])

        if not any(swing_points.get(llo["id"], 0) for llo in llos):
            st.warning(f"No swing points assigned for „{hlo['name']}“ yet.")
            continue

        chosen = chosen_by_hlo.get(hlo["id"])
        table = pd.DataFrame([
            {
                "hlo": hlo["name"],
                "llo": llo["name"],
                "attribute": llo.get("attribute", ""),
                "unit": llo.get("unit", ""),
                "points": swing_points.get(llo["id"], 0),
                # Meta-Swing-Punkte nur beim Low-level objective, das das High-level objective im Meta Swing vertritt
                "meta_points": (
                    meta_points.get(llo["id"]) if chosen is not None and llo["id"] == chosen["id"] else None
                ),
            }
            for llo in llos
        ])
        tables.append(table)

        st.dataframe(table.drop(columns="hlo"), hide_index=True, column_config=column_config)

    if tables:
        # Excel-Export: alle Low-level objectives in einer Tabelle; Spaltennamen der Ziele wie in der
        # Excel-Vorlage, die übrigen wie in der Anzeige
        export_labels = {key: col["label"] for key, col in column_config.items()}
        export_labels.update(hlo="High_level_objective", llo="Low_level_objective")
        results = pd.concat(tables, ignore_index=True).rename(columns=export_labels)
        # Stakeholder als erste Spalte, damit sich Exporte mehrerer Personen zusammenführen lassen
        results.insert(0, "Stakeholder", stakeholder)
        buffer = io.BytesIO()
        with pd.ExcelWriter(buffer, engine="openpyxl") as writer:
            results.to_excel(writer, sheet_name="Results", index=False)

        # Dateiname mit Stakeholder, nur unbedenkliche Zeichen
        file_suffix = re.sub(r"[^\w-]+", "_", stakeholder).strip("_")
        st.download_button(
            "Download results (Excel)",
            data=buffer.getvalue(),
            file_name=f"mcda_results_{file_suffix}.xlsx" if file_suffix else "mcda_results.xlsx",
            mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
            icon=":material/download:",
        )

    nav.footer()
