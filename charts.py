# charts.py

import plotly.express as px
import plotly.graph_objects as go
import pandas as pd
import streamlit as st


# ==========================================
# Chart Style Configuration
# ==========================================

DARK_COLORS = ["#00D4FF", "#7B61FF", "#FF6B6B", "#FFD93D", "#6BCB77", "#4D96FF", "#FF922B", "#845EC2"]


def apply_style(fig, height, width, theme="plotly_dark", show_grid=True):
    fig.update_layout(
        height=height,
        width=width,
        template=theme,
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        font=dict(color="#E6EDF3"),
        margin=dict(l=40, r=40, t=50, b=40),
    )

    fig.update_xaxes(showgrid=show_grid, gridcolor="rgba(255,255,255,0.08)")
    fig.update_yaxes(showgrid=show_grid, gridcolor="rgba(255,255,255,0.08)")

    return fig


# ==========================================
# Intelligent Chart Builders
# ==========================================

def build_histogram(df, column):
    fig = px.histogram(df, x=column, title=f"Distribution of {column}", color_discrete_sequence=DARK_COLORS)
    return fig


def build_boxplot(df, column):
    fig = px.box(df, y=column, title=f"Boxplot of {column}")
    return fig


def build_bar(df, column):
    counts = df[column].value_counts().reset_index()
    counts.columns = [column, "Count"]
    fig = px.bar(counts, x=column, y="Count", title=f"Category Distribution of {column}", color_discrete_sequence=DARK_COLORS)
    return fig


def build_scatter(df, x, y):
    if len(df) > 10000:
        df_sample = df.sample(n=10000, random_state=42)
        fig = px.scatter(df_sample, x=x, y=y, title=f"{y} vs {x} (Sampled to 10k)")
    else:
        fig = px.scatter(df, x=x, y=y, title=f"{y} vs {x}")
    return fig


def build_line(df, x, y):
    df_sorted = df.sort_values(by=x)
    fig = px.line(df_sorted, x=x, y=y, title=f"{y} Over Time")
    return fig


def build_correlation_heatmap(corr_matrix):
    fig = go.Figure(
        data=go.Heatmap(
            z=corr_matrix.values,
            x=corr_matrix.columns,
            y=corr_matrix.columns,
            colorscale=[[0, "#0E1117"], [0.5, "#00D4FF"], [1, "#7B61FF"]]
        )
    )
    fig.update_layout(title="Correlation Heatmap")
    return fig


# ==========================================
# Auto Initial Chart Generation
# ==========================================

def generate_initial_charts(df, analysis_results, style_config):
    charts = {}

    height = style_config["height"]
    width = style_config["width"]
    theme = style_config["theme"]
    show_grid = style_config["show_grid"]

    numeric_cols = analysis_results["overview"]["numeric_columns"]
    categorical_cols = analysis_results["overview"]["categorical_columns"]
    time_info = analysis_results["time_series_info"]
    corr_matrix = analysis_results["correlation_matrix"]

    # 1️⃣ Time Series First Priority
    if time_info:
        fig = build_line(df, time_info["time_column"], time_info["default_metric"])
        fig = apply_style(fig, height, width, theme, show_grid)
        charts["time_series_default"] = fig

    # 2️⃣ Numeric Distributions
    for col in numeric_cols[:2]:
        fig = build_histogram(df, col)
        fig = apply_style(fig, height, width, theme, show_grid)
        charts[f"hist_{col}"] = fig

    # 3️⃣ Categorical Distribution
    for col in categorical_cols[:1]:
        fig = build_bar(df, col)
        fig = apply_style(fig, height, width, theme, show_grid)
        charts[f"bar_{col}"] = fig

    # 4️⃣ Correlation Heatmap
    if corr_matrix is not None:
        fig = build_correlation_heatmap(corr_matrix)
        fig = apply_style(fig, height, width, theme, show_grid)
        charts["correlation_heatmap"] = fig

    return charts


# ==========================================
# Dynamic Chart Operations
# ==========================================

def add_chart(df, chart_registry, chart_type, style_config, **kwargs):

    height = style_config["height"]
    width = style_config["width"]
    theme = style_config["theme"]
    show_grid = style_config["show_grid"]

    fig = None
    chart_id = None

    if chart_type == "histogram":
        col = kwargs.get("column")
        fig = build_histogram(df, col)
        chart_id = f"hist_{col}"

    elif chart_type == "boxplot":
        col = kwargs.get("column")
        fig = build_boxplot(df, col)
        chart_id = f"box_{col}"

    elif chart_type == "bar":
        col = kwargs.get("column")
        fig = build_bar(df, col)
        chart_id = f"bar_{col}"

    elif chart_type == "scatter":
        x = kwargs.get("x")
        y = kwargs.get("y")
        fig = build_scatter(df, x, y)
        chart_id = f"scatter_{x}_{y}"

    elif chart_type == "line":
        x = kwargs.get("x")
        y = kwargs.get("y")
        fig = build_line(df, x, y)
        chart_id = f"line_{x}_{y}"

    if fig:
        fig = apply_style(fig, height, width, theme, show_grid)
        chart_registry[chart_id] = fig

    return chart_registry


def replace_chart(df, chart_registry, target_id, chart_type, style_config, **kwargs):

    if target_id not in chart_registry:
        return chart_registry

    # Remove existing
    del chart_registry[target_id]

    # Add new with same id
    updated_registry = add_chart(df, chart_registry, chart_type, style_config, **kwargs)

    return updated_registry


def remove_chart(chart_registry, target_id):
    if target_id in chart_registry:
        del chart_registry[target_id]
    return chart_registry


# ==========================================
# Render All Charts
# ==========================================

def render_charts(chart_registry):
    for chart_id, fig in chart_registry.items():
        st.plotly_chart(fig, use_container_width=False)