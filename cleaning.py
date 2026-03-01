# cleaning.py

import pandas as pd
import numpy as np


# ==========================================
# Detect Datetime Columns
# ==========================================

def detect_datetime_columns(df):
    datetime_cols = []

    for col in df.columns:

        # Only attempt detection on object columns
        if df[col].dtype != "object":
            continue

        sample = df[col].dropna().astype(str).head(20)

        # Try converting sample only
        converted = pd.to_datetime(sample, errors="coerce")

        success_rate = converted.notna().sum() / len(sample) if len(sample) > 0 else 0

        # Require at least 80% of sample to convert successfully
        if success_rate > 0.8:
            datetime_cols.append(col)

    return datetime_cols


# ==========================================
# Main Cleaning Function
# ==========================================

def clean_data(df, config):
    """
    Cleans dataset based on configuration.
    Returns:
        df_clean (DataFrame)
        cleaning_log (list of transformation descriptions)
    """

    df_clean = df.copy()
    cleaning_log = []

    # ------------------------------------------
    # Remove Duplicates
    # ------------------------------------------

    if config.get("remove_duplicates", True):
        dup_count = df_clean.duplicated().sum()
        if dup_count > 0:
            df_clean.drop_duplicates(inplace=True)
            cleaning_log.append(f"Removed {dup_count} duplicate rows.")

    # ------------------------------------------
    # Handle Missing Values
    # ------------------------------------------

    for col in df_clean.columns:

        missing_count = df_clean[col].isna().sum()

        if missing_count > 0:

            # Numeric Columns
            if pd.api.types.is_numeric_dtype(df_clean[col]):

                if config.get("numeric_fill", "median") == "mean":
                    value = df_clean[col].mean()
                    df_clean[col].fillna(value, inplace=True)
                    cleaning_log.append(
                        f"Filled {missing_count} missing values in '{col}' with mean ({round(value, 4)})."
                    )

                else:
                    value = df_clean[col].median()
                    df_clean[col].fillna(value, inplace=True)
                    cleaning_log.append(
                        f"Filled {missing_count} missing values in '{col}' with median ({round(value, 4)})."
                    )

            # Categorical Columns
            else:
                modes = df_clean[col].mode()

                if not modes.empty:
                    value = modes.iloc[0]  # Deterministic first mode
                    df_clean[col].fillna(value, inplace=True)
                    cleaning_log.append(
                        f"Filled {missing_count} missing values in '{col}' with mode ('{value}')."
                    )
                else:
                    # Edge case: column entirely NaN
                    df_clean[col].fillna("Unknown", inplace=True)
                    cleaning_log.append(
                        f"Column '{col}' had all missing values. Filled with 'Unknown'."
                    )

    # ------------------------------------------
    # Strip Whitespace from Object Columns
    # ------------------------------------------

    for col in df_clean.select_dtypes(include="object").columns:
        df_clean[col] = df_clean[col].astype(str).str.strip()

    # ------------------------------------------
    # Detect and Convert Datetime Columns
    # ------------------------------------------

    datetime_cols = detect_datetime_columns(df_clean)

    for col in datetime_cols:
        df_clean[col] = pd.to_datetime(df_clean[col], errors="coerce")
        cleaning_log.append(f"Converted '{col}' to datetime format.")

    # ------------------------------------------
    # Remove Constant Columns
    # ------------------------------------------

    if config.get("remove_constants", True):
        constant_cols = [
            col for col in df_clean.columns if df_clean[col].nunique(dropna=False) <= 1
        ]

        if constant_cols:
            df_clean.drop(columns=constant_cols, inplace=True)
            cleaning_log.append(
                f"Removed constant columns: {constant_cols}"
            )

    # ------------------------------------------
    # Final Shape Logging
    # ------------------------------------------

    cleaning_log.append(
        f"Final dataset shape after cleaning: {df_clean.shape[0]} rows × {df_clean.shape[1]} columns."
    )

    return df_clean, cleaning_log