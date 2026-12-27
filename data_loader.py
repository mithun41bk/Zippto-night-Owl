"""Cached read-only data loaders and filter helpers reading validated project datasets."""

import json
import os
import numpy as np
import pandas as pd
import streamlit as st

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
RAW_DIR = os.path.join(ROOT, "data", "raw")
PROC_DIR = os.path.join(ROOT, "data", "processed")
CLOUD_DIR = os.path.join(PROC_DIR, "cloud")
REF_DIR = os.path.join(ROOT, "data", "reference")


@st.cache_data(show_spinner="Loading delivered orders…")
def load_delivered() -> pd.DataFrame:
    pq_path = os.path.join(CLOUD_DIR, "final_analysis.parquet")
    if os.path.exists(pq_path):
        df = pd.read_parquet(pq_path)
    else:
        df = pd.read_csv(
            os.path.join(PROC_DIR, "final_analysis.csv"),
            parse_dates=["created_at_ist", "refund_at_ist", "order_date", "signup_date", "assigned_at"],
        )
    df["promo_clean"] = df["promo_code"].fillna("NO_PROMO")
    df["delay_minutes"] = df["delivered_minutes"] - df["promised_minutes"]
    df["is_late"] = ~df["on_time"]
    df["is_night"] = df["is_night"].astype(bool)
    df["since_launch"] = df["since_launch"].astype(bool)
    df["on_time"] = df["on_time"].astype(bool)
    df["is_refunded"] = df["is_refunded"].astype(bool)
    df["night_enabled"] = df["night_enabled"].astype(bool)
    return df


@st.cache_data(show_spinner="Loading all valid orders…")
def load_merged() -> pd.DataFrame:
    pq_path = os.path.join(CLOUD_DIR, "merged_orders.parquet")
    if os.path.exists(pq_path):
        df = pd.read_parquet(pq_path)
    else:
        df = pd.read_csv(
            os.path.join(PROC_DIR, "merged_orders.csv"),
            parse_dates=["created_at_ist", "refund_at_ist", "signup_date", "assigned_at"],
        )
    df["order_date"] = df["created_at_ist"].dt.normalize()
    df["hour_ist"] = df["created_at_ist"].dt.hour
    df["is_night"] = df["hour_ist"] < 4
    df["period"] = np.where(df["is_night"], "Night", "Day")
    df["since_launch"] = df["created_at_ist"] >= pd.Timestamp("2026-09-28")
    df["week_num"] = ((df["created_at_ist"] - pd.Timestamp("2026-08-03")).dt.days // 7) + 1
    df["display_status"] = np.where(
        df["status"] == "CANCELLED",
        "Cancelled",
        np.where(df["is_refunded"], "Refunded", "Delivered"),
    )
    return df


@st.cache_data(show_spinner=False)
def load_dims() -> dict:
    customers = pd.read_csv(os.path.join(RAW_DIR, "customers.csv"), parse_dates=["signup_date"])
    stores = pd.read_csv(os.path.join(RAW_DIR, "stores.csv"))
    riders = pd.read_csv(os.path.join(RAW_DIR, "riders.csv"))
    experiments = pd.read_csv(os.path.join(RAW_DIR, "experiment_assignment.csv"), parse_dates=["assigned_at"])
    rider_cost = pd.read_csv(os.path.join(REF_DIR, "cost_rider_by_hour.csv"))
    with open(os.path.join(REF_DIR, "cost_sheet.json")) as f:
        cost_sheet = json.load(f)
    return {
        "customers": customers,
        "stores": stores,
        "riders": riders,
        "experiments": experiments,
        "rider_cost": rider_cost,
        "cost_sheet": cost_sheet,
    }


@st.cache_data(show_spinner="Checking raw data audit…")
def load_raw_dq_audit() -> dict:
    json_path = os.path.join(CLOUD_DIR, "dq_audit_summary.json")
    if os.path.exists(json_path):
        with open(json_path, "r", encoding="utf-8") as f:
            d = json.load(f)
        d["missing_df"] = pd.DataFrame(d.pop("missing_rows"))
        return d
    raw = pd.read_csv(os.path.join(RAW_DIR, "orders.csv"))
    raw_rows = len(raw)
    dup_exact = int(raw.duplicated().sum())
    dup_oid = int(raw_rows - raw["order_id"].nunique())
    raw_dedup = raw.drop_duplicates(subset=["order_id"], keep="first")
    test_raw = int(raw["is_test"].sum())
    test_unique = int(raw_dedup["is_test"].sum())
    dup_test = int(raw[raw["is_test"]].duplicated(subset=["order_id"]).sum())
    dup_real = dup_oid - dup_test
    non_test = raw_dedup[~raw_dedup["is_test"]]
    refund_rows = int((non_test["status"] == "REFUNDED").sum())
    cancelled_rows = int((non_test["status"] == "CANCELLED").sum())
    delivered_rows = int((non_test["status"] == "DELIVERED").sum())
    utc_rows = int((raw["source_system"] == "legacy_pos").sum())
    canonical = {"Bengaluru", "Mumbai", "Gurugram", "Hyderabad"}
    non_canon_cities = int((~raw["city"].isin(canonical)).sum())
    missing = raw.isna().sum()
    missing_df = missing[missing > 0].reset_index()
    missing_df.columns = ["column", "missing_count"]
    missing_df["missing_pct"] = (missing_df["missing_count"] / raw_rows * 100).round(2)
    return {
        "raw_rows": raw_rows,
        "dup_exact": dup_exact,
        "dup_near": dup_oid - dup_exact,
        "dup_oid": dup_oid,
        "dup_real": dup_real,
        "dup_test": dup_test,
        "test_raw": test_raw,
        "test_unique": test_unique,
        "refund_rows": refund_rows,
        "cancelled_rows": cancelled_rows,
        "delivered_rows": delivered_rows,
        "utc_rows": utc_rows,
        "ist_rows": raw_rows - utc_rows,
        "non_canon_cities": non_canon_cities,
        "raw_city_variants": int(raw["city"].nunique()),
        "missing_df": missing_df,
    }


def apply_filters(df: pd.DataFrame, filters: dict, include_status: bool = False) -> pd.DataFrame:
    """Apply global sidebar filters consistently to any order-level DataFrame."""
    out = df
    d_start = pd.Timestamp(filters["global_date_start"])
    d_end = pd.Timestamp(filters["global_date_end"])
    out = out[(out["order_date"] >= d_start) & (out["order_date"] <= d_end)]
    if filters["global_city"]:
        out = out[out["city"].isin(filters["global_city"])]
    if filters["global_period"] != "All":
        out = out[out["period"] == filters["global_period"]]
    if filters["global_store"]:
        out = out[out["store_id"].isin(filters["global_store"])]
    if filters["global_exp"] != "All":
        out = out[out["experiment_group"] == filters["global_exp"]]
    if include_status and filters["global_status"] != "All":
        if "display_status" in out.columns:
            out = out[out["display_status"] == filters["global_status"]]
        elif filters["global_status"] == "Refunded":
            out = out[out["is_refunded"]]
        elif filters["global_status"] == "Delivered":
            out = out[out["status"] == "DELIVERED"]
        elif filters["global_status"] == "Cancelled":
            out = out[out["status"] == "CANCELLED"]
    return out


def filters_are_active(filters: dict) -> bool:
    from config import DEFAULT_FILTERS
    return any(filters[k] != DEFAULT_FILTERS[k] for k in DEFAULT_FILTERS)
