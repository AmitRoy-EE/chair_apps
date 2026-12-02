"""Seiteninterne Navigation der MCDA-Seminar-App.

Die App läuft als einzelne Seite innerhalb der chair_apps-Sammlung (pages/-Ordner).
`st.navigation` würde dort die Navigation der gesamten Sammlung ersetzen, daher wird
die aktuelle Unterseite im Session State gespeichert und in der Sidebar umgeschaltet.
"""

from dataclasses import dataclass
from typing import Callable

import streamlit as st

# Session-State-Schlüssel: ID der aktuell angezeigten Unterseite
PAGE_KEY = "mcda_seminar_page"
# Session-State-Schlüssel: Reihenfolge aller Unterseiten des aktuellen Durchlaufs
_ORDER_KEY = "_mcda_seminar_page_order"


@dataclass(frozen=True)
class Page:
    id: str
    title: str
    icon: str
    render: Callable[[], None]


def goto(page_id):
    st.session_state[PAGE_KEY] = page_id


def set_pages(sections):
    """Seiten des aktuellen Durchlaufs merken und die gültige aktuelle Seite zurückgeben."""
    order = [p for pages in sections.values() for p in pages]
    st.session_state[_ORDER_KEY] = order
    if st.session_state.get(PAGE_KEY) not in {p.id for p in order}:
        st.session_state[PAGE_KEY] = order[0].id
    return next(p for p in order if p.id == st.session_state[PAGE_KEY])


def sidebar(sections):
    """Unterseiten nach Abschnitten gruppiert in der Sidebar anzeigen."""
    current = st.session_state[PAGE_KEY]
    with st.sidebar:
        st.subheader("MCDA Seminar")
        for section, pages in sections.items():
            # Abschnittsüberschrift (h4): größer als eine Caption, kleiner als der Sidebar-Titel
            st.markdown(f"#### {section}")
            for page in pages:
                st.button(
                    page.title,
                    icon=page.icon,
                    key=f"mcda_seminar_nav_{page.id}",
                    type="primary" if page.id == current else "tertiary",
                    on_click=goto,
                    args=(page.id,),
                )


def link(page_id, label, icon=None):
    """Link-artiger Button, der zur Unterseite `page_id` wechselt."""
    st.button(
        label,
        icon=icon,
        key=f"mcda_seminar_link_{page_id}_{label}",
        type="tertiary",
        on_click=goto,
        args=(page_id,),
    )


def footer():
    """Links zur vorherigen und nächsten Seite."""
    pages = st.session_state[_ORDER_KEY]
    index = next(i for i, p in enumerate(pages) if p.id == st.session_state[PAGE_KEY])
    st.divider()
    if index > 0:
        link(pages[index - 1].id, f"← Back to {pages[index - 1].title}")
    if index < len(pages) - 1:
        link(pages[index + 1].id, f"Next Step: {pages[index + 1].title} →")
