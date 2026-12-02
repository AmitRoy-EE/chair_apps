import streamlit as st

from . import hierarchy
from . import nav


def render():
    st.title("Overview")
    st.caption("Objective hierarchy of all high-level objectives, their low-level objectives and the attributes that measure them.")

    if not hierarchy.render():
        st.warning("Add High-Level and Low-Level Objectives first.")
        nav.link("high-level-objectives", "← Back to High-Level Objectives")

    nav.footer()
