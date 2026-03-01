# state_manager.py

import streamlit as st


def initialize_state():
    if "raw_df" not in st.session_state:
        st.session_state.raw_df = None

    if "clean_df" not in st.session_state:
        st.session_state.clean_df = None

    if "clean_config" not in st.session_state:
        st.session_state.clean_config = {
            "numeric_fill": "median",        # mean / median
            "categorical_fill": "mode",   # Unknown / most_frequent
            "remove_duplicates": True,
            "remove_constants": True
        }

    if "cleaning_log" not in st.session_state:
        st.session_state.cleaning_log = []

    if "analysis_summary" not in st.session_state:
        st.session_state.analysis_summary = {}

    if "charts" not in st.session_state:
        st.session_state.charts = {}

    if "insights_text" not in st.session_state:
        st.session_state.insights_text = ""

    if "assistant_messages" not in st.session_state:
        st.session_state.assistant_messages = []