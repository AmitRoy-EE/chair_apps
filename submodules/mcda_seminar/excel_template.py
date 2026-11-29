"""Excel-Vorlage einlesen und als Download erzeugen.

Spalten: High Level Goal | Criterion | Unit | Description | Worst Case | Best Case.
"""

import io
import uuid

import pandas as pd

COLUMNS = ["High Level Goal", "Criterion", "Unit", "Description", "Worst Case", "Best Case"]

# Beispielzeilen für die herunterladbare Vorlage
EXAMPLE_ROWS = [
    ["Exciting adults", "Sports opportunities", "no. of activities", "Number of different sport activities on offer", 0, 8],
    ["Exciting adults", "Discover new things", "no. of places", "Places nobody in the family has been to yet", 0, 5],
    ["Relaxing", "Travel stress", "scale 1-10", "1 = no stress, 10 = very stressful journey", 10, 1],
    ["Relaxing", "No work", "hrs work/day", "Hours per day spent on cooking, cleaning etc.", 5, 0],
    ["Low costs", "Costs", "CHF/person", "Total costs of the holiday per person", 3000, 800],
]


def new_id():
    return uuid.uuid4().hex[:8]


def template_bytes():
    """Excel-Vorlage mit Kopfzeile und einigen Beispielzeilen als Bytes (für st.download_button)."""
    df = pd.DataFrame(EXAMPLE_ROWS, columns=COLUMNS)
    buffer = io.BytesIO()
    with pd.ExcelWriter(buffer, engine="openpyxl") as writer:
        df.to_excel(writer, sheet_name="Template", index=False)
        sheet = writer.sheets["Template"]
        for column, width in zip("ABCDEF", [20, 24, 18, 48, 12, 12]):
            sheet.column_dimensions[column].width = width
        sheet.freeze_panes = "A2"
    return buffer.getvalue()


def parse(file):
    """Gibt (categories, subcategories, ranges) im Format der Session-State-Einträge zurück.

    Eine Kopfzeile wird erkannt und übersprungen. Leere Zellen in der Goal-Spalte
    (z. B. verbundene Zellen) übernehmen das Goal der Zeile darüber.
    """
    df = pd.read_excel(file, header=None)
    if df.shape[1] >= 6:
        df = df.iloc[:, :6]
        df.columns = ["goal", "criterion", "unit", "description", "worst", "best"]
    elif df.shape[1] == 5:
        # Älteres Format ohne Beschreibung
        df.columns = ["goal", "criterion", "unit", "worst", "best"]
        df["description"] = None
    elif df.shape[1] == 4:
        # Älteres Format ohne Einheit und Beschreibung
        df.columns = ["goal", "criterion", "worst", "best"]
        df["unit"] = None
        df["description"] = None
    else:
        raise ValueError(
            "The template needs the columns High Level Goal, Criterion, Unit, Description, "
            "Worst Case, Best Case."
        )

    worst = pd.to_numeric(df["worst"], errors="coerce")
    best = pd.to_numeric(df["best"], errors="coerce")
    # Kopfzeile: Worst/Best Case sind Text statt Zahlen
    if len(df) and pd.isna(worst.iloc[0]) and pd.isna(best.iloc[0]) and isinstance(df["worst"].iloc[0], str):
        df, worst, best = df.iloc[1:], worst.iloc[1:], best.iloc[1:]

    df = df.assign(goal=df["goal"].ffill(), worst=worst, best=best)
    df = df[df["criterion"].notna() & df["goal"].notna()]

    categories, subcategories, ranges = [], {}, {}
    cat_ids = {}
    for row in df.itertuples():
        goal = str(row.goal).strip()
        criterion = str(row.criterion).strip()
        if not goal or not criterion:
            continue
        if goal not in cat_ids:
            cat_ids[goal] = new_id()
            categories.append({"id": cat_ids[goal], "name": goal})
            subcategories[cat_ids[goal]] = []
        sub_id = new_id()
        unit = "" if pd.isna(row.unit) else str(row.unit).strip()
        description = "" if pd.isna(row.description) else str(row.description).strip()
        subcategories[cat_ids[goal]].append(
            {"id": sub_id, "name": criterion, "unit": unit, "description": description}
        )
        ranges[sub_id] = {
            "min": None if pd.isna(row.worst) else float(row.worst),
            "max": None if pd.isna(row.best) else float(row.best),
        }

    if not categories:
        raise ValueError("No criteria found in the template.")
    return categories, subcategories, ranges
