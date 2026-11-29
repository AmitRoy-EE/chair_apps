"""Übersichtsabbildung der Zielhierarchie: Gesamtziel → High Level Goals → Kriterien (als SVG)."""

from html import escape

import streamlit as st

ROOT_LABEL = "Overall objective"

ROW_H = 30          # vertikaler Abstand zweier Kriterien
GROUP_GAP = 18      # zusätzlicher Abstand zwischen zwei High Level Goals (Platz für das Label)
R = 10              # Kreisradius
FONT = 14
CHAR_W = 7.6        # geschätzte Zeichenbreite bei FONT px
PAD = 12
LINE = "#c8c8c8"
NODE_FILL = "#eef5fd"
LEAF_FILL = "#56b4e9"
TEXT = "#262730"


def _text_w(text):
    return len(text) * CHAR_W


def _curve(x1, y1, x2, y2):
    mx = (x1 + x2) / 2
    return f'<path d="M{x1},{y1} C{mx},{y1} {mx},{y2} {x2},{y2}" />'


def _fmt(value):
    if value is None:
        return "–"
    return f"{value:g}"


def _leaf_label(row):
    unit = row.get("unit", "").strip()
    return f"{row['name']} [{unit}]" if unit else row["name"]


def _leaf_tooltip(row, ranges):
    parts = [_leaf_label(row)]
    if row.get("description", "").strip():
        parts.append(row["description"].strip())
    rng = ranges.get(row["id"])
    if rng and (rng.get("min") is not None or rng.get("max") is not None):
        parts.append(f"Worst case: {_fmt(rng.get('min'))} · Best case: {_fmt(rng.get('max'))}")
    return "\n".join(parts)


def svg(categories, subcategories, ranges=None):
    """SVG-Markup der Hierarchie. Leere Goals/Kriterien werden ausgelassen."""
    ranges = ranges or {}
    groups = []
    for cat in categories:
        if not cat["name"].strip():
            continue
        rows = [r for r in subcategories.get(cat["id"], []) if r["name"].strip()]
        groups.append((cat, rows))
    if not groups:
        return None

    # x-Positionen der drei Ebenen
    x_root = PAD + _text_w(ROOT_LABEL) + 6 + R
    goal_w = max(_text_w(cat["name"]) for cat, _ in groups)
    x_goal = x_root + max(140, goal_w / 2 + 60)
    leaf_labels = [_leaf_label(r) for _, rows in groups for r in rows]
    x_leaf = x_goal + max(180, goal_w / 2 + 60)
    width = x_leaf + R + 6 + max((_text_w(t) for t in leaf_labels), default=0) + PAD

    # y-Positionen: Kriterien zeilenweise, Goal mittig über seinen Kriterien
    y = PAD + FONT + 8 + R
    goal_nodes = []
    for cat, rows in groups:
        leaf_ys = []
        for _ in rows or [None]:
            leaf_ys.append(y)
            y += ROW_H
        goal_nodes.append((cat, rows, leaf_ys, sum(leaf_ys) / len(leaf_ys)))
        y += GROUP_GAP
    height = y - ROW_H - GROUP_GAP + R + PAD
    y_root = sum(g[3] for g in goal_nodes) / len(goal_nodes)

    lines, nodes, labels = [], [], []
    for cat, rows, leaf_ys, y_goal in goal_nodes:
        lines.append(_curve(x_root + R, y_root, x_goal - R, y_goal))
        nodes.append(
            f'<circle cx="{x_goal}" cy="{y_goal}" r="{R}" fill="{NODE_FILL}">'
            f"<title>{escape(cat['name'])}</title></circle>"
        )
        labels.append(
            f'<text x="{x_goal}" y="{y_goal - R - 6}" text-anchor="middle">{escape(cat["name"])}</text>'
        )
        for row, y_leaf in zip(rows, leaf_ys):
            lines.append(_curve(x_goal + R, y_goal, x_leaf - R, y_leaf))
            nodes.append(
                f'<circle cx="{x_leaf}" cy="{y_leaf}" r="{R}" fill="{LEAF_FILL}">'
                f"<title>{escape(_leaf_tooltip(row, ranges))}</title></circle>"
            )
            labels.append(
                f'<text x="{x_leaf + R + 6}" y="{y_leaf}" dominant-baseline="central">'
                f"<title>{escape(_leaf_tooltip(row, ranges))}</title>{escape(_leaf_label(row))}</text>"
            )
    nodes.append(f'<circle cx="{x_root}" cy="{y_root}" r="{R}" fill="{NODE_FILL}" />')
    labels.append(
        f'<text x="{x_root - R - 6}" y="{y_root}" text-anchor="end" dominant-baseline="central">'
        f"{ROOT_LABEL}</text>"
    )

    # Eigenständiges SVG mit festen Farben und weißem Hintergrund: wird als Bild eingebunden
    # und muss daher ohne Seiten-CSS (und auch im Dark Mode) lesbar sein.
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {width:.0f} {height:.0f}" '
        f'width="{width:.0f}" height="{height:.0f}" '
        f'font-family="Helvetica, Arial, sans-serif" font-size="{FONT}">'
        f'<rect width="100%" height="100%" rx="8" fill="#ffffff" />'
        f'<g fill="none" stroke="{LINE}" stroke-width="2">{"".join(lines)}</g>'
        f'<g stroke="{TEXT}" stroke-width="1.2">{"".join(nodes)}</g>'
        f'<g fill="{TEXT}">{"".join(labels)}</g>'
        "</svg>"
    )


def render():
    """Zeichnet die Hierarchie aus dem Session State. Gibt False zurück, wenn noch nichts da ist."""
    markup = svg(
        st.session_state.get("categories", []),
        st.session_state.get("subcategories", {}),
        st.session_state.get("ranges", {}),
    )
    if markup is None:
        return False
    st.image(markup)
    return True
