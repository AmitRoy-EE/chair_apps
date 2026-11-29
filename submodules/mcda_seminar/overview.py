import streamlit as st

from . import hierarchy
from . import nav


def render():
    st.title("Overview")
    st.caption("Objective hierarchy of all high level goals and their criteria.")

    if not hierarchy.render():
        st.warning("Add High Level Goals and Criteria first.")
        nav.link("goals", "← Back to High Level Goals")

    nav.footer()
