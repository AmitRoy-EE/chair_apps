# MCDA Seminar

Student version of the MCDA app (swing weighting) for the seminar. Students define
high-level objectives, low-level objectives with the attributes that measure them and
their value ranges, rank and score the options in a Base Swing per high-level objective
and a Meta Swing across high-level objectives, and download the resulting points
as an Excel file to calculate the weights themselves.

Original repository: https://gitlab.ruhr-uni-bochum.de/niedejh7/mcda-app-studis

## Integration into chair_apps

- Entry point: `run()` in `app.py`, called by `pages/4_MCDA_Seminar.py`.
- The app is a package (relative imports), so its generic module names
  (`nav`, `swing`, …) do not clash with other apps.
- `st.navigation` cannot be used here, because it would replace the navigation of the
  whole app collection. Instead, `nav.py` stores the current sub page in
  `st.session_state["mcda_seminar_page"]` and shows the sub pages in the sidebar.
- Requires Streamlit >= 1.51 (`st.components.v2` for the drag & drop swing cards) and `openpyxl`.

## Files

| File | Content |
| --- | --- |
| `app.py` | Builds the sub pages (Base Swing pages per high-level objective) and runs the current one |
| `nav.py` | Sidebar navigation, back/next links |
| `high_level_objectives.py`, `low_level_objectives.py`, `value_range.py`, `overview.py` | Setup pages |
| `swing_pages.py`, `swing.py`, `meta_swing.py` | Base and Meta Swing |
| `results.py` | Results table and Excel export |
| `excel_template.py` | Excel template download and import |
| `hierarchy.py` | SVG of the objective hierarchy |
