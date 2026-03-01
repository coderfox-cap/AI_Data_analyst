# analysis.py

import pandas as pd
import numpy as np
from scipy.stats import skew
import streamlit as st


# ==========================================
# Dataset Overview
# ==========================================

def dataset_overview(df):
    overview = {
        "shape": df.shape,
        "columns": list(df.columns),
        "dtypes": df.dtypes.astype(str).to_dict(),
        "numeric_columns": df.select_dtypes(include=np.number).columns.tolist(),
        "categorical_columns": df.select_dtypes(include="object").columns.tolist(),
        "datetime_columns": df.select_dtypes(include="datetime").columns.tolist(),
    }

    return overview


# ==========================================
# Missing Value Summary
# ==========================================

@st.cache_data
def missing_summary(df):
    missing = df.isna().sum()
    missing_percent = (missing / len(df)) * 100

    result = pd.DataFrame({
        "Missing Count": missing,
        "Missing %": missing_percent.round(2)
    })

    return result[result["Missing Count"] > 0]


# ==========================================
# Numeric Summary Statistics
# ==========================================

@st.cache_data
def numeric_summary(df):
    numeric_df = df.select_dtypes(include=np.number)

    if numeric_df.empty:
        return {}

    summary = numeric_df.describe().T
    summary["skewness"] = numeric_df.apply(lambda x: skew(x, bias=False))
    summary["variance"] = numeric_df.var()

    return summary.round(4)


# ==========================================
# Categorical Summary
# ==========================================

def categorical_summary(df):
    cat_cols = df.select_dtypes(include="object").columns

    cat_summary = {}

    for col in cat_cols:
        value_counts = df[col].value_counts().head(10)
        cat_summary[col] = value_counts.to_dict()

    return cat_summary


# ==========================================
# Correlation Analysis
# ==========================================

@st.cache_data
def correlation_analysis(df):
    numeric_df = df.select_dtypes(include=np.number)

    if numeric_df.shape[1] < 2:
        return None, None

    corr_matrix = numeric_df.corr()

    # Find strongest correlations
    corr_pairs = (
        corr_matrix.where(np.triu(np.ones(corr_matrix.shape), k=1).astype(bool))
        .stack()
        .reset_index()
    )

    corr_pairs.columns = ["Feature 1", "Feature 2", "Correlation"]
    corr_pairs["Abs Correlation"] = corr_pairs["Correlation"].abs()

    top_corr = corr_pairs.sort_values(
        by="Abs Correlation", ascending=False
    ).head(5)

    return corr_matrix.round(4), top_corr.round(4)


# ==========================================
# Time-Series Detection
# ==========================================

@st.cache_data
def detect_time_series(df):
    datetime_cols = df.select_dtypes(include="datetime").columns.tolist()

    if not datetime_cols:
        return None

    # Choose first datetime column
    time_col = datetime_cols[0]

    numeric_cols = df.select_dtypes(include=np.number).columns.tolist()

    if not numeric_cols:
        return None

    # Choose first numeric metric for default analysis
    metric = numeric_cols[0]

    return {
        "time_column": time_col,
        "default_metric": metric
    }


# ==========================================
# Master Analysis Function
# ==========================================

def run_full_analysis(df):
    overview = dataset_overview(df)
    missing = missing_summary(df)
    num_summary = numeric_summary(df)
    cat_summary = categorical_summary(df)
    corr_matrix, top_corr = correlation_analysis(df)
    time_series_info = detect_time_series(df)

    analysis_results = {
        "overview": overview,
        "missing": missing,
        "numeric_summary": num_summary,
        "categorical_summary": cat_summary,
        "correlation_matrix": corr_matrix,
        "top_correlations": top_corr,
        "time_series_info": time_series_info
    }

    return analysis_results