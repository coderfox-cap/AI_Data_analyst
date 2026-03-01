# app.py

import streamlit as st
import pandas as pd

from state_manager import initialize_state
from cleaning import clean_data
from analysis import run_full_analysis
from charts import (
    generate_initial_charts,
    render_charts,
    add_chart,
    replace_chart,
    remove_chart
)
from agent import create_client, interpret_command
from insights import generate_insights, generate_recommendations


# ==========================================================
# CONFIGURATION
# ==========================================================

st.set_page_config(
    page_title="AI Data Intelligence",
    page_icon="🧠",
    layout="wide",
    initial_sidebar_state="expanded"
)

API_KEY = st.secrets.get("OPENROUTER_API_KEY", "")
if not API_KEY:
    st.warning("Please set OPENROUTER_API_KEY in your Streamlit secrets.")

MODEL = "openrouter/free"
REC_MODEL = "liquid/lfm-2.5-1.2b-instruct:free"

client = create_client(API_KEY)
initialize_state()

# Default chart style (no user controls)
style_config = {
    "height": 450,
    "width": 700,
    "theme": "plotly_dark",
    "show_grid": True
}


# ==========================================================
# CUSTOM CSS
# ==========================================================

st.markdown("""
<style>
    .main-title {
        font-size: 2rem;
        font-weight: 700;
        color: #1A1A2E;
        margin-bottom: 0.2rem;
    }
    .sub-title {
        font-size: 0.95rem;
        color: #555555;
        margin-bottom: 1.5rem;
    }
    [data-testid="stSidebar"] {
        background-color: #161B22;
        border-right: 1px solid rgba(0, 212, 255, 0.1);
    }
    [data-testid="stSidebar"] .stRadio > label {
        font-size: 1.05rem;
        font-weight: 600;
        color: #FFFFFF !important;
    }
    [data-testid="stSidebar"] .stRadio div[role="radiogroup"] label {
        color: #FFFFFF !important;
        font-size: 1rem;
    }
    [data-testid="stSidebar"] .stRadio div[role="radiogroup"] label span {
        color: #FFFFFF !important;
    }
    [data-testid="stSidebar"] p, [data-testid="stSidebar"] span,
    [data-testid="stSidebar"] label, [data-testid="stSidebar"] div {
        color: #FFFFFF !important;
    }
    [data-testid="stSidebar"] hr {
        border-color: rgba(0, 212, 255, 0.2);
    }
    .card {
        background: #F8F9FA;
        border: 1px solid #E0E0E0;
        border-radius: 12px;
        padding: 1.2rem 1.5rem;
        margin-bottom: 1rem;
    }
    .section-header {
        font-size: 1.2rem;
        font-weight: 600;
        color: #1A1A2E;
        margin-bottom: 0.8rem;
        padding-bottom: 0.4rem;
        border-bottom: 2px solid #00D4FF;
    }
    .metric-row {
        display: flex;
        gap: 1rem;
        margin-bottom: 1rem;
    }
    .metric-card {
        background: #F0F4FF;
        border: 1px solid #D0D7E3;
        border-radius: 10px;
        padding: 1rem 1.2rem;
        flex: 1;
        text-align: center;
    }
    .metric-value {
        font-size: 1.8rem;
        font-weight: 700;
        color: #0066CC;
    }
    .metric-label {
        font-size: 0.8rem;
        color: #555555;
        text-transform: uppercase;
        letter-spacing: 0.05em;
    }
    .log-item {
        padding: 0.4rem 0.8rem;
        margin: 0.3rem 0;
        border-left: 3px solid #0066CC;
        background: #F0F4FF;
        border-radius: 0 6px 6px 0;
        font-size: 0.9rem;
        color: #1A1A2E;
    }
    .insight-text {
        background: #F8F9FA;
        border: 1px solid #E0E0E0;
        border-radius: 10px;
        padding: 1.5rem;
        color: #1A1A2E;
        line-height: 1.7;
    }
    #MainMenu {visibility: hidden;}
    footer {visibility: hidden;}
    header {visibility: hidden;}
    .stTextInput > div > div > input {
        background-color: #FFFFFF;
        border: 1px solid #D0D7E3;
        color: #1A1A2E;
        border-radius: 8px;
    }
    [data-testid="stFileUploader"] {
        border: 2px dashed #0066CC;
        border-radius: 12px;
        padding: 1rem;
    }
    .stDataFrame {
        border-radius: 10px;
        overflow: hidden;
    }
    .chat-msg-user {
        background: #E8F0FE;
        border-radius: 10px;
        padding: 0.6rem 1rem;
        margin: 0.3rem 0;
        color: #1A1A2E;
        text-align: right;
    }
    .chat-msg-bot {
        background: #F0F4FF;
        border-left: 3px solid #0066CC;
        border-radius: 0 10px 10px 0;
        padding: 0.6rem 1rem;
        margin: 0.3rem 0;
        color: #1A1A2E;
    }
    .dataset-badge {
        background: rgba(0, 212, 255, 0.15);
        border: 1px solid rgba(0, 212, 255, 0.4);
        border-radius: 8px;
        padding: 0.5rem 1rem;
        color: #FFFFFF !important;
        font-weight: 600;
        margin-bottom: 1rem;
    }
</style>
""", unsafe_allow_html=True)


# ==========================================================
# SIDEBAR - NAVIGATION ONLY
# ==========================================================

with st.sidebar:
    st.markdown("### 🧠 AI Data Intelligence")
    st.markdown("---")

    if st.session_state.get("current_file"):
        st.markdown(
            f'<div class="dataset-badge">✅ {st.session_state.current_file}</div>',
            unsafe_allow_html=True
        )

    page = st.radio(
        "Navigate",
        ["📊 Overview", "📈 Analysis", "💡 Insights", "🎯 Recommendations"],
        label_visibility="collapsed"
    )

    st.markdown("---")
    st.markdown(
        "<p style='color: #8B949E; font-size: 0.75rem; text-align: center;'>"
        "Powered by OpenRouter AI</p>",
        unsafe_allow_html=True
    )


# ==========================================================
# HELPER: Chat Assistant (reusable across pages)
# ==========================================================

def render_chat_assistant(page_key, placeholder_text, context_summary, handle_action):
    chat_key = f"chat_{page_key}"
    if chat_key not in st.session_state:
        st.session_state[chat_key] = []

    st.markdown("")
    st.markdown('<p class="section-header">🤖 AI Assistant</p>', unsafe_allow_html=True)

    for msg in st.session_state[chat_key]:
        if msg["role"] == "user":
            st.markdown(f'<div class="chat-msg-user">🧑 {msg["content"]}</div>', unsafe_allow_html=True)
        else:
            st.markdown(f'<div class="chat-msg-bot">🤖 {msg["content"]}</div>', unsafe_allow_html=True)

    user_input = st.chat_input(placeholder_text, key=f"chat_input_{page_key}")

    if user_input:
        st.session_state[chat_key].append({"role": "user", "content": user_input})
        result = interpret_command(client, MODEL, user_input, context_summary)

        if result["type"] == "action":
            response = handle_action(result["data"])
            st.session_state[chat_key].append({"role": "bot", "content": response})
        else:
            st.session_state[chat_key].append({"role": "bot", "content": result["data"]})

        st.rerun()


# ==========================================================
# HEADER
# ==========================================================

st.markdown('<p class="main-title">🧠 AI Data Intelligence Platform</p>', unsafe_allow_html=True)
st.markdown('<p class="sub-title">Upload · Clean · Analyze · Get AI-Powered Insights</p>', unsafe_allow_html=True)


# ==========================================================
# PAGE: OVERVIEW (file uploader lives here)
# ==========================================================

if page == "📊 Overview":

    uploaded_file = st.file_uploader("📂 Upload CSV or Excel", type=["csv", "xlsx", "xls"])

    if uploaded_file:
        if uploaded_file.name != st.session_state.get("current_file"):
            if uploaded_file.name.endswith(".csv"):
                df = pd.read_csv(uploaded_file)
            else:
                df = pd.read_excel(uploaded_file)

            st.session_state.raw_df = df
            st.session_state.current_file = uploaded_file.name

            # Cleaning
            df_clean, cleaning_log = clean_data(df, st.session_state.clean_config)
            st.session_state.clean_df = df_clean
            st.session_state.cleaning_log = cleaning_log

            # Analysis
            analysis_results = run_full_analysis(df_clean)
            st.session_state.analysis_summary = analysis_results

            # Charts
            st.session_state.charts = generate_initial_charts(
                df_clean, analysis_results, style_config
            )

            # Insights + Recommendations (reset)
            st.session_state.recommendations_text = ""
            with st.spinner("🤖 AI is generating insights..."):
                try:
                    st.session_state.insights_text = generate_insights(
                        client, MODEL, analysis_results
                    )
                except Exception as e:
                    st.session_state.insights_text = (
                        f"AI Insights unavailable.\n\nReason:\n{str(e)}"
                    )

    # Show data if loaded (persists from session_state even after page switch)
    if st.session_state.clean_df is not None:
        df_clean = st.session_state.clean_df
        cleaning_log = st.session_state.cleaning_log
        analysis_results = st.session_state.analysis_summary

        # --- Metrics Row ---
        col1, col2, col3, col4 = st.columns(4)
        with col1:
            st.metric("Rows", df_clean.shape[0])
        with col2:
            st.metric("Columns", df_clean.shape[1])
        with col3:
            st.metric("Numeric", len(analysis_results["overview"]["numeric_columns"]))
        with col4:
            st.metric("Categorical", len(analysis_results["overview"]["categorical_columns"]))

        st.markdown("")

        # --- Cleaning Log ---
        st.markdown('<p class="section-header">🧹 Cleaning Log</p>', unsafe_allow_html=True)
        for log in cleaning_log:
            st.markdown(f'<div class="log-item">{log}</div>', unsafe_allow_html=True)

        st.markdown("")

        # --- Dataset Preview ---
        st.markdown('<p class="section-header">📋 Cleaned Dataset Preview</p>', unsafe_allow_html=True)
        st.dataframe(df_clean.head(10), use_container_width=True)

        # --- Download ---
        st.download_button(
            "📥 Download Cleaned Dataset",
            st.session_state.clean_df.to_csv(index=False),
            file_name="cleaned_dataset.csv",
            mime="text/csv"
        )

        # --- Chat Assistant ---
        context_summary = {
            "columns": list(df_clean.columns),
            "existing_charts": list(st.session_state.charts.keys())
        }

        def handle_overview_action(action):
            if action["action"] == "change_numeric_fill":
                st.session_state.clean_config["numeric_fill"] = action["value"]
                df_new, log_new = clean_data(
                    st.session_state.raw_df, st.session_state.clean_config
                )
                st.session_state.clean_df = df_new
                st.session_state.cleaning_log = log_new
                return f"✅ Numeric fill changed to '{action['value']}' and dataset re-cleaned."
            elif action["action"] == "drop_column":
                col = action["column"]
                if col in st.session_state.clean_df.columns:
                    st.session_state.clean_df.drop(columns=[col], inplace=True)
                    return f"✅ Column '{col}' dropped."
                return f"⚠ Column '{col}' not found."
            elif action["action"] == "export_cleaned_dataset":
                return "✅ Use the download button above to export."
            return "ℹ️ Action processed."

        render_chat_assistant("overview", "Ask me to modify cleaning, drop columns, or export data...", context_summary, handle_overview_action)

    else:
        st.info("📂 Upload a dataset above to get started.")


# ==========================================================
# PAGE: ANALYSIS
# ==========================================================

elif page == "📈 Analysis":

    if st.session_state.clean_df is None:
        st.info("📂 Please upload a dataset in the Overview page first.")
    else:
        st.markdown('<p class="section-header">📊 Interactive Charts</p>', unsafe_allow_html=True)
        render_charts(st.session_state.charts)

        context_summary = {
            "columns": list(st.session_state.clean_df.columns),
            "existing_charts": list(st.session_state.charts.keys())
        }

        def handle_analysis_action(action):
            if action["action"] == "add_chart":
                st.session_state.charts = add_chart(
                    st.session_state.clean_df,
                    st.session_state.charts,
                    action["chart_type"],
                    style_config,
                    column=action.get("column"),
                    x=action.get("x"),
                    y=action.get("y")
                )
                return "✅ Chart added."
            elif action["action"] == "replace_chart":
                st.session_state.charts = replace_chart(
                    st.session_state.clean_df,
                    st.session_state.charts,
                    action["target_id"],
                    action["chart_type"],
                    style_config,
                    column=action.get("column"),
                    x=action.get("x"),
                    y=action.get("y")
                )
                return "✅ Chart replaced."
            elif action["action"] == "remove_chart":
                st.session_state.charts = remove_chart(
                    st.session_state.charts,
                    action["target_id"]
                )
                return "✅ Chart removed."
            return "ℹ️ Action processed."

        render_chat_assistant("analysis", "Ask me to add, replace, or remove charts...", context_summary, handle_analysis_action)


# ==========================================================
# PAGE: INSIGHTS
# ==========================================================

elif page == "💡 Insights":

    if st.session_state.clean_df is None:
        st.info("📂 Please upload a dataset in the Overview page first.")
    elif st.session_state.insights_text and st.session_state.insights_text.strip():

        st.markdown('<p class="section-header">💡 AI-Generated Insights</p>', unsafe_allow_html=True)
        st.markdown(
            f'<div class="insight-text">{st.session_state.insights_text}</div>',
            unsafe_allow_html=True
        )

        if "AI Insights unavailable" in st.session_state.insights_text:
            st.warning("⚠ AI features may be limited due to model availability.")

        context_summary = {
            "columns": list(st.session_state.clean_df.columns)
        }

        def handle_insights_action(action):
            if action["action"] == "regenerate_insights":
                try:
                    st.session_state.insights_text = generate_insights(
                        client, MODEL, st.session_state.analysis_summary
                    )
                    return "✅ Insights regenerated successfully."
                except Exception as e:
                    return f"❌ Failed: {str(e)}"
            return "ℹ️ Action processed."

        render_chat_assistant("insights", "Ask me to regenerate insights or explain findings...", context_summary, handle_insights_action)

    else:
        st.info("📂 No insights available. Please upload a dataset first.")


# ==========================================================
# PAGE: RECOMMENDATIONS
# ==========================================================

elif page == "🎯 Recommendations":

    if st.session_state.clean_df is None:
        st.info("📂 Please upload a dataset in the Overview page first.")
    elif st.session_state.insights_text and "AI Insights unavailable" not in st.session_state.insights_text:

        st.markdown('<p class="section-header">🎯 Strategic Recommendations</p>', unsafe_allow_html=True)

        if "recommendations_text" not in st.session_state or not st.session_state.recommendations_text:
            with st.spinner("🤖 Generating recommendations..."):
                try:
                    st.session_state.recommendations_text = generate_recommendations(
                        client, REC_MODEL, st.session_state.insights_text
                    )
                except Exception as e:
                    st.session_state.recommendations_text = f"❌ Failed: {str(e)}"

        st.markdown(
            f'<div class="insight-text">{st.session_state.recommendations_text}</div>',
            unsafe_allow_html=True
        )

        context_summary = {
            "columns": list(st.session_state.clean_df.columns)
        }

        def handle_rec_action(action):
            if action["action"] == "regenerate_insights":
                try:
                    st.session_state.recommendations_text = generate_recommendations(
                        client, REC_MODEL, st.session_state.insights_text
                    )
                    return "✅ Recommendations regenerated."
                except Exception as e:
                    return f"❌ Failed: {str(e)}"
            return "ℹ️ Action processed."

        render_chat_assistant("recommendations", "Ask me to refine or regenerate recommendations...", context_summary, handle_rec_action)

    else:
        st.info("📂 No recommendations available. Generate insights first.")