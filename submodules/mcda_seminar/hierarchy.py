"""Übersichtsabbildung der Zielhierarchie: Gesamtziel → High-level objectives → Low-level objectives → Attribute (als SVG)."""

from html import escape

import streamlit as st

ROOT_LABEL = "Overall objective"

ROW_H = 30          # vertikaler Abstand zweier Low-level objectives
GROUP_GAP = 18      # zusätzlicher Abstand zwischen zwei High-level objectives (Platz für das Label)
HEAD_GAP = 14       # Abstand zwischen Spaltenüberschriften und erstem Eintrag
ATTR_GAP = 40       # Mindestabstand zwischen Low-level-objective-Label und Attribut-Spalte
R = 10              # Kreisradius
FONT = 14
CHAR_W = 7.6        # geschätzte Zeichenbreite bei FONT px
PAD = 12
LINE = "#c8c8c8"
NODE_FILL = "#eef5fd"
LEAF_FILL = "#56b4e9"
TEXT = "#262730"
ATTR_TEXT = "#5f6370"

HEAD_HLO = "High-level objectives"
HEAD_LLO = "Low-level objectives"
HEAD_ATTR = "Attributes [unit]"


def _text_w(text):
    return len(text) * CHAR_W


def _curve(x1, y1, x2, y2):
    mx = (x1 + x2) / 2
    return f'<path d="M{x1},{y1} C{mx},{y1} {mx},{y2} {x2},{y2}" />'


def _fmt(value):
    if value is None:
        return "–"
    return f"{value:g}"


def _attr_label(llo):
    """„Attribut [Einheit]“ – die Einheit gehört zum Attribut."""
    attribute = llo.get("attribute", "").strip()
    unit = llo.get("unit", "").strip()
    if attribute and unit:
        return f"{attribute} [{unit}]"
    return attribute or (f"[{unit}]" if unit else "")


def _leaf_tooltip(llo, ranges):
    parts = [llo["name"]]
    if attr := _attr_label(llo):
        parts.append(f"Attribute: {attr}")
    if llo.get("description", "").strip():
        parts.append(llo["description"].strip())
    rng = ranges.get(llo["id"])
    if rng and (rng.get("min") is not None or rng.get("max") is not None):
        parts.append(f"Worst case: {_fmt(rng.get('min'))} · Best case: {_fmt(rng.get('max'))}")
    return "\n".join(parts)


def svg(hl_objectives, ll_objectives, ranges=None):
    """SVG-Markup der Hierarchie. Leere High-/Low-level objectives werden ausgelassen."""
    ranges = ranges or {}
    groups = []
    for hlo in hl_objectives:
        if not hlo["name"].strip():
            continue
        llos = [llo for llo in ll_objectives.get(hlo["id"], []) if llo["name"].strip()]
        groups.append((hlo, llos))
    if not groups:
        return None

    # x-Positionen der Ebenen: Gesamtziel, High-level, Low-level objectives, Attribute
    x_root = PAD + _text_w(ROOT_LABEL) + 6 + R
    hlo_w = max(_text_w(hlo["name"]) for hlo, _ in groups)
    x_hlo = x_root + max(140, hlo_w / 2 + 60)
    x_llo = x_hlo + max(180, hlo_w / 2 + 60)
    llo_w = max((_text_w(llo["name"]) for _, llos in groups for llo in llos), default=0)
    llo_w = max(llo_w, _text_w(HEAD_LLO) - R - 6)
    x_attr = x_llo + R + 6 + llo_w + ATTR_GAP
    attr_w = max((_text_w(_attr_label(llo)) for _, llos in groups for llo in llos), default=0)
    width = x_attr + max(attr_w, _text_w(HEAD_ATTR)) + PAD

    # y-Positionen: Low-level objectives zeilenweise, High-level objective mittig daneben
    y_head = PAD + FONT
    y = y_head + HEAD_GAP + FONT + 8 + R
    hlo_nodes = []
    for hlo, llos in groups:
        leaf_ys = []
        for _ in llos or [None]:
            leaf_ys.append(y)
            y += ROW_H
        hlo_nodes.append((hlo, llos, leaf_ys, sum(leaf_ys) / len(leaf_ys)))
        y += GROUP_GAP
    height = y - ROW_H - GROUP_GAP + R + PAD
    y_root = sum(g[3] for g in hlo_nodes) / len(hlo_nodes)

    lines, leaders, nodes, labels = [], [], [], []
    for hlo, llos, leaf_ys, y_hlo in hlo_nodes:
        lines.append(_curve(x_root + R, y_root, x_hlo - R, y_hlo))
        nodes.append(
            f'<circle cx="{x_hlo}" cy="{y_hlo}" r="{R}" fill="{NODE_FILL}">'
            f"<title>{escape(hlo['name'])}</title></circle>"
        )
        labels.append(
            f'<text x="{x_hlo}" y="{y_hlo - R - 6}" text-anchor="middle">{escape(hlo["name"])}</text>'
        )
        for llo, y_leaf in zip(llos, leaf_ys):
            tooltip = escape(_leaf_tooltip(llo, ranges))
            lines.append(_curve(x_hlo + R, y_hlo, x_llo - R, y_leaf))
            nodes.append(
                f'<circle cx="{x_llo}" cy="{y_leaf}" r="{R}" fill="{LEAF_FILL}">'
                f"<title>{tooltip}</title></circle>"
            )
            labels.append(
                f'<text x="{x_llo + R + 6}" y="{y_leaf}" dominant-baseline="central">'
                f"<title>{tooltip}</title>{escape(llo['name'])}</text>"
            )
            if attr := _attr_label(llo):
                # Gepunktete Linie vom Low-level objective zu seinem Attribut
                x_from = x_llo + R + 6 + _text_w(llo["name"]) + 6
                leaders.append(f'<line x1="{x_from}" y1="{y_leaf}" x2="{x_attr - 6}" y2="{y_leaf}" />')
                labels.append(
                    f'<text x="{x_attr}" y="{y_leaf}" dominant-baseline="central" fill="{ATTR_TEXT}">'
                    f"<title>{tooltip}</title>{escape(attr)}</text>"
                )
    nodes.append(f'<circle cx="{x_root}" cy="{y_root}" r="{R}" fill="{NODE_FILL}" />')
    labels.append(
        f'<text x="{x_root - R - 6}" y="{y_root}" text-anchor="end" dominant-baseline="central">'
        f"{ROOT_LABEL}</text>"
    )
    heads = (
        f'<text x="{x_hlo}" y="{y_head}" text-anchor="middle">{HEAD_HLO}</text>'
        f'<text x="{x_llo - R}" y="{y_head}">{HEAD_LLO}</text>'
        f'<text x="{x_attr}" y="{y_head}">{escape(HEAD_ATTR)}</text>'
    )

    # Eigenständiges SVG mit festen Farben und weißem Hintergrund: wird als Bild eingebunden
    # und muss daher ohne Seiten-CSS (und auch im Dark Mode) lesbar sein.
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {width:.0f} {height:.0f}" '
        f'width="{width:.0f}" height="{height:.0f}" '
        f'font-family="Helvetica, Arial, sans-serif" font-size="{FONT}">'
        f'<rect width="100%" height="100%" rx="8" fill="#ffffff" />'
        f'<g fill="{ATTR_TEXT}" font-weight="bold">{heads}</g>'
        f'<g fill="none" stroke="{LINE}" stroke-width="2">{"".join(lines)}</g>'
        f'<g stroke="{LINE}" stroke-width="1.5" stroke-dasharray="2 4">{"".join(leaders)}</g>'
        f'<g stroke="{TEXT}" stroke-width="1.2">{"".join(nodes)}</g>'
        f'<g fill="{TEXT}">{"".join(labels)}</g>'
        "</svg>"
    )


def render():
    """Zeichnet die Hierarchie aus dem Session State. Gibt False zurück, wenn noch nichts da ist."""
    markup = svg(
        st.session_state.get("high_level_objectives", []),
        st.session_state.get("low_level_objectives", {}),
        st.session_state.get("ranges", {}),
    )
    if markup is None:
        return False
    st.image(markup)
    return True
