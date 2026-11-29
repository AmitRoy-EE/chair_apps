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
        "Points from the Base Swing for every criterion and from the Meta Swing for the "
        "criterion that represents its high level goal. Use them to calculate the weights yourself."
    )

    categories = [c for c in st.session_state.get("categories", []) if c["name"].strip()]
    swing_points = st.session_state.get("swing_points", {})
    meta_points = st.session_state.get("meta_swing_points", {})
    rows_by_cat = meta_swing.rated_rows_by_cat()

    if not any(rows_by_cat.values()):
        st.warning("Rate the Base Swing options first")
        nav.footer()
        st.stop()

    # Kriterium je Oberziel, das im Meta Swing verglichen wurde
    chosen_by_cat, _ = meta_swing.pick_criteria(1)
    if not meta_points:
        st.warning("No points assigned in the Meta Swing yet.")

    column_config = {
        "goal": st.column_config.TextColumn("High Level Goal"),
        "criterion": st.column_config.TextColumn("Criterion"),
        "points": st.column_config.NumberColumn("Base Swing Points"),
        "meta_points": st.column_config.NumberColumn("Meta Swing Points"),
    }

    tables = []
    for cat in categories:
        rows = rows_by_cat[cat["id"]]
        if not rows:
            continue

        st.subheader(cat["name"])

        if not any(swing_points.get(r["id"], 0) for r in rows):
            st.warning(f"No swing points assigned for „{cat['name']}“ yet.")
            continue

        chosen = chosen_by_cat.get(cat["id"])
        table = pd.DataFrame([
            {
                "goal": cat["name"],
                "criterion": r["name"],
                "points": swing_points.get(r["id"], 0),
                # Meta-Swing-Punkte nur beim Kriterium, das das Oberziel im Meta Swing vertritt
                "meta_points": (
                    meta_points.get(r["id"]) if chosen is not None and r["id"] == chosen["id"] else None
                ),
            }
            for r in rows
        ])
        tables.append(table)

        st.dataframe(table.drop(columns="goal"), hide_index=True, column_config=column_config)

    if tables:
        # Excel-Export: alle Kriterien in einer Tabelle, Spaltennamen wie in der Anzeige
        results = pd.concat(tables, ignore_index=True).rename(
            columns={key: col["label"] for key, col in column_config.items()}
        )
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
