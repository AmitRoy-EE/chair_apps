"""Excel-Vorlage einlesen und als Download erzeugen.

Spalten: High_level_objective | Low_level_objective | Attribute | Unit | Description |
Worst Case | Best Case.

Die Spalten werden über die Kopfzeile erkannt (Groß-/Kleinschreibung, Leerzeichen,
Binde- und Unterstriche egal), ihre Reihenfolge spielt daher keine Rolle.
"""

import io
import re
import uuid

import pandas as pd

COLUMNS = [
    "High_level_objective",
    "Low_level_objective",
    "Attribute",
    "Unit",
    "Description",
    "Worst Case",
    "Best Case",
]

# Normalisierte Kopfzeile -> interner Feldname
_HEADER_ALIASES = {
    "highlevelobjective": "hlo",
    "objectivel2": "hlo",
    "lowlevelobjective": "llo",
    "objectivel1": "llo",
    "attribute": "attribute",
    "unit": "unit",
    "description": "description",
    "worstcase": "worst",
    "worst": "worst",
    "bestcase": "best",
    "best": "best",
}
_REQUIRED = {"hlo": "High_level_objective", "llo": "Low_level_objective", "worst": "Worst Case", "best": "Best Case"}

def new_id():
    return uuid.uuid4().hex[:8]


def template_bytes(rows=()):
    """Excel-Vorlage als Bytes (für st.download_button): nur Kopfzeile, optional mit `rows` gefüllt."""
    df = pd.DataFrame(list(rows), columns=COLUMNS)
    buffer = io.BytesIO()
    with pd.ExcelWriter(buffer, engine="openpyxl") as writer:
        df.to_excel(writer, sheet_name="Template", index=False)
        sheet = writer.sheets["Template"]
        for column, width in zip("ABCDEFG", [22, 22, 18, 18, 48, 12, 12]):
            sheet.column_dimensions[column].width = width
        sheet.freeze_panes = "A2"
    return buffer.getvalue()


def _normalize(header):
    return re.sub(r"[\s_\-]+", "", str(header)).lower()


def parse(file):
    """Gibt (high_level_objectives, low_level_objectives, ranges) im Format der Session-State-Einträge zurück.

    Die erste Zeile muss die Kopfzeile sein. Leere Zellen in der High_level_objective-Spalte
    (z. B. verbundene Zellen) übernehmen den Eintrag der Zeile darüber.
    """
    df = pd.read_excel(file)
    df = df.rename(columns={c: _HEADER_ALIASES.get(_normalize(c), c) for c in df.columns})
    missing = [label for field, label in _REQUIRED.items() if field not in df.columns]
    if missing:
        raise ValueError(
            f"Missing column(s): {', '.join(missing)}. The first row must contain the column names "
            f"{', '.join(COLUMNS)}."
        )
    for optional in ("attribute", "unit", "description"):
        if optional not in df.columns:
            df[optional] = None

    df = df.assign(
        hlo=df["hlo"].ffill(),
        worst=pd.to_numeric(df["worst"], errors="coerce"),
        best=pd.to_numeric(df["best"], errors="coerce"),
    )
    df = df[df["llo"].notna() & df["hlo"].notna()]

    def text(value):
        return "" if pd.isna(value) else str(value).strip()

    hl_objectives, ll_objectives, ranges = [], {}, {}
    hlo_ids = {}
    for row in df.itertuples():
        hlo_name, llo_name = text(row.hlo), text(row.llo)
        if not hlo_name or not llo_name:
            continue
        if hlo_name not in hlo_ids:
            hlo_ids[hlo_name] = new_id()
            hl_objectives.append({"id": hlo_ids[hlo_name], "name": hlo_name})
            ll_objectives[hlo_ids[hlo_name]] = []
        llo_id = new_id()
        ll_objectives[hlo_ids[hlo_name]].append({
            "id": llo_id,
            "name": llo_name,
            "attribute": text(row.attribute),
            "unit": text(row.unit),
            "description": text(row.description),
        })
        ranges[llo_id] = {
            "min": None if pd.isna(row.worst) else float(row.worst),
            "max": None if pd.isna(row.best) else float(row.best),
        }

    if not hl_objectives:
        raise ValueError("No low-level objectives found in the template.")
    return hl_objectives, ll_objectives, ranges
