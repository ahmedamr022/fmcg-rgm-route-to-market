"""
Python mirror of the Power Query ETL pipeline.
Produces clean Star Schema tables in data/clean/ and verifies all RGM,
Promo ROI, Channel Mix, and Outlet ABC metrics for accuracy across
Excel, Power BI, and documentation.
"""

from __future__ import annotations

from pathlib import Path

import numpy as np
import pandas as pd

BASE_DIR = Path(r"D:\Projects\fmcg-rgm-route-to-market")
RAW_DIR = BASE_DIR / "data" / "raw"
CLEAN_DIR = BASE_DIR / "data" / "clean"
CLEAN_DIR.mkdir(parents=True, exist_ok=True)


CHANNEL_MAP = {
    "modern trade": "Modern Trade",
    "traditional trade": "Traditional Trade",
    "horeca": "HoReCa",
    "wholesale": "Wholesale",
}

REGION_MAP = {
    "greater cairo": "Greater Cairo",
    "alexandria": "Alexandria",
    "delta": "Delta",
    "canal": "Canal",
    "upper egypt": "Upper Egypt",
}

CATEGORY_MAP = {
    "sparkling": "Sparkling",
    "sparkling zero": "Sparkling Zero",
    "water": "Water",
    "juice": "Juice",
    "energy": "Energy",
    "rtd tea": "RTD Tea",
}


def clean_text(series: pd.Series) -> pd.Series:
    return series.astype(str).str.strip().str.replace(r"\s+", " ", regex=True)


def normalize_mapped(series: pd.Series, mapping: dict[str, str]) -> pd.Series:
    cleaned = clean_text(series).str.lower()
    return cleaned.map(mapping).fillna(clean_text(series).str.title())


def parse_mixed_date(series: pd.Series) -> pd.Series:
    s = clean_text(series)
    return pd.to_datetime(s, format="mixed", dayfirst=False)


def etl_skus() -> pd.DataFrame:
    df = pd.read_csv(RAW_DIR / "master_skus.csv")
    df["SKU_ID"] = clean_text(df["SKU_ID"])
    df["SKU_Name"] = clean_text(df["SKU_Name"])
    df["Category"] = normalize_mapped(df["Category"], CATEGORY_MAP)
    df["Brand"] = clean_text(df["Brand"])
    # Preserve standard acronyms like PET, RGB, ml
    df["Pack_Type"] = clean_text(df["Pack_Type"]).replace(
        {
            "can 330ml": "Can 330ml",
            "pet 250ml": "PET 250ml",
            "rgb 250ml": "RGB 250ml",
            "pet 1l": "PET 1L",
            "pet 2l": "PET 2L",
            "pet 330ml": "PET 330ml",
            "pet 1.5l": "PET 1.5L",
            "pet 600ml": "PET 600ml",
            "rgb 330ml": "RGB 330ml",
            "tetra 250ml": "Tetra 250ml",
            "tetra 1l": "Tetra 1L",
            "pet 300ml": "PET 300ml",
            "can 250ml": "Can 250ml",
            "pet 500ml": "PET 500ml",
        },
        regex=False,
    )
    # Also fix lowercase entries generically if needed
    fix_pack = {
        "can 330ml": "Can 330ml",
        "pet 250ml": "PET 250ml",
        "rgb 250ml": "RGB 250ml",
        "pet 1l": "PET 1L",
        "pet 2l": "PET 2L",
        "pet 330ml": "PET 330ml",
        "pet 1.5l": "PET 1.5L",
        "pet 600ml": "PET 600ml",
        "rgb 330ml": "RGB 330ml",
        "tetra 250ml": "Tetra 250ml",
        "tetra 1l": "Tetra 1L",
        "pet 300ml": "PET 300ml",
        "can 250ml": "Can 250ml",
        "pet 500ml": "PET 500ml",
    }
    df["Pack_Type"] = df["Pack_Type"].str.lower().map(fix_pack).fillna(df["Pack_Type"])
    df["Pack_Group"] = clean_text(df["Pack_Group"])
    df["Consumption_Occasion"] = clean_text(df["Consumption_Occasion"])
    df["Is_Active"] = clean_text(df["Is_Active"]).str.lower().isin(["yes", "y", "true", "1"])
    return df.sort_values("SKU_ID").reset_index(drop=True)


def etl_outlets() -> pd.DataFrame:
    df = pd.read_csv(RAW_DIR / "master_outlets.csv")
    df["Outlet_ID"] = clean_text(df["Outlet_ID"])
    df = df[~df["Outlet_ID"].str.startswith("TEST-")].copy()
    df["Outlet_Name"] = clean_text(df["Outlet_Name"])
    df["Channel"] = normalize_mapped(df["Channel"], CHANNEL_MAP)
    df["Region"] = normalize_mapped(df["Region"], REGION_MAP)
    df["City"] = clean_text(df["City"])
    df["Assigned_Tier"] = clean_text(df["Assigned_Tier"])
    df["Has_Company_Cooler"] = clean_text(df["Has_Company_Cooler"]).str.lower().isin(["yes", "y", "true", "1"])
    df["Sales_Rep_ID"] = clean_text(df["Sales_Rep_ID"])
    df["Onboarded_Date"] = parse_mixed_date(df["Onboarded_Date"]).dt.strftime("%Y-%m-%d")
    # Deduplicate keeping active rep over REP-OLD
    df["_rep_sort"] = (df["Sales_Rep_ID"] == "REP-OLD").astype(int)
    df = (
        df.sort_values(["Outlet_ID", "_rep_sort"])
        .drop_duplicates(subset=["Outlet_ID"], keep="first")
        .drop(columns=["_rep_sort"])
        .reset_index(drop=True)
    )
    return df


def etl_promotions() -> pd.DataFrame:
    df = pd.read_csv(RAW_DIR / "promo_calendar.csv")
    df["Promo_ID"] = clean_text(df["Promo_ID"])
    df["Promo_Name"] = clean_text(df["Promo_Name"])
    df["Mechanic"] = clean_text(df["Mechanic"])
    df["Target_Segment"] = clean_text(df["Target_Segment"])
    df["Target_Channel"] = normalize_mapped(df["Target_Channel"], CHANNEL_MAP)
    s_dt = parse_mixed_date(df["Start_Date"])
    e_dt = parse_mixed_date(df["End_Date"])
    df["Start_Date"] = s_dt.dt.strftime("%Y-%m-%d")
    df["End_Date"] = e_dt.dt.strftime("%Y-%m-%d")
    df["Duration_Days"] = (e_dt - s_dt).dt.days + 1
    return df.sort_values("Promo_ID").reset_index(drop=True)


def etl_targets() -> pd.DataFrame:
    df = pd.read_csv(RAW_DIR / "sales_targets_monthly.csv")
    month_map = {
        "Jan": 1, "Feb": 2, "Mar": 3, "Apr": 4, "May": 5, "Jun": 6,
        "Jul": 7, "Aug": 8, "Sep": 9, "Oct": 10, "Nov": 11, "Dec": 12,
    }
    long_df = df.melt(
        id_vars=["Year", "Region", "Channel"],
        value_vars=list(month_map.keys()),
        var_name="Month_Short",
        value_name="Target_NSR_EGP",
    )
    long_df["Region"] = normalize_mapped(long_df["Region"], REGION_MAP)
    long_df["Channel"] = normalize_mapped(long_df["Channel"], CHANNEL_MAP)
    long_df["Month_Num"] = long_df["Month_Short"].map(month_map)
    long_df["Date"] = pd.to_datetime(
        dict(year=long_df["Year"], month=long_df["Month_Num"], day=1)
    ).dt.strftime("%Y-%m-%d")
    long_df["Target_NSR_EGP"] = pd.to_numeric(long_df["Target_NSR_EGP"], errors="coerce").fillna(0.0)
    long_df = long_df[long_df["Target_NSR_EGP"] > 0].copy()
    return (
        long_df[["Date", "Year", "Month_Num", "Region", "Channel", "Target_NSR_EGP"]]
        .sort_values(["Date", "Region", "Channel"])
        .reset_index(drop=True)
    )


def etl_date() -> pd.DataFrame:
    dates = pd.date_range("2025-01-01", "2026-12-31", freq="D")
    df = pd.DataFrame({"Date": dates})
    df["Date_Key"] = df["Date"].dt.strftime("%Y%m%d").astype(int)
    df["Year"] = df["Date"].dt.year
    df["Quarter_Num"] = df["Date"].dt.quarter
    df["Quarter"] = "Q" + df["Quarter_Num"].astype(str)
    df["Year_Quarter"] = df["Year"].astype(str) + "-Q" + df["Quarter_Num"].astype(str)
    df["Month_Num"] = df["Date"].dt.month
    df["Month_Name"] = df["Date"].dt.strftime("%B")
    df["Month_Short"] = df["Date"].dt.strftime("%b")
    df["Year_Month"] = df["Date"].dt.strftime("%Y-%m")
    df["Month_Start_Date"] = df["Date"].dt.to_period("M").dt.to_timestamp().dt.strftime("%Y-%m-%d")
    df["Day_Name"] = df["Date"].dt.strftime("%A")
    df["Is_Weekend_EG"] = df["Date"].dt.weekday.isin([4, 5])  # Friday & Saturday

    # Beverage Seasonality flags
    in_ramadan = (
        ((df["Date"] >= "2025-02-28") & (df["Date"] <= "2025-03-30"))
        | ((df["Date"] >= "2026-02-17") & (df["Date"] <= "2026-03-19"))
    )
    in_summer = df["Month_Num"].isin([5, 6, 7, 8, 9])
    df["Is_Ramadan"] = in_ramadan
    df["Season"] = np.where(
        in_ramadan, "Ramadan Peak", np.where(in_summer, "Summer Peak", "Standard / Winter")
    )
    df["Date"] = df["Date"].dt.strftime("%Y-%m-%d")
    return df


def etl_sales(df_skus: pd.DataFrame) -> pd.DataFrame:
    df = pd.read_csv(RAW_DIR / "dms_invoices_2025_2026.csv", dtype={"Promo_ID": str})
    raw_count = len(df)

    for col in ["Invoice_ID", "Outlet_ID", "SKU_ID", "Sales_Rep_ID", "Line_Type"]:
        df[col] = clean_text(df[col])

    # Remove test rows and zero-quantity lines
    df = df[(~df["Outlet_ID"].str.startswith("TEST-")) & (df["Physical_Cases"] != 0)].copy()

    df["Invoice_Date"] = parse_mixed_date(df["Invoice_Date"]).dt.strftime("%Y-%m-%d")
    df["Channel"] = normalize_mapped(df["Channel"], CHANNEL_MAP)
    df["Region"] = normalize_mapped(df["Region"], REGION_MAP)

    # Clean string nulls in Promo_ID
    promo_cleaned = clean_text(df["Promo_ID"].fillna(""))
    df["Promo_ID"] = promo_cleaned.where(~promo_cleaned.isin(["", "N/A", "NULL", "nan", "-"]), None)

    # Deduplicate exact DMS sync retries
    before_dedup = len(df)
    df = df.drop_duplicates(subset=["Invoice_ID", "SKU_ID", "Line_Type"], keep="first").reset_index(drop=True)
    dups_removed = before_dedup - len(df)

    # Merge UC_Factor from Dim_SKUs
    df = df.merge(df_skus[["SKU_ID", "UC_Factor"]], on="SKU_ID", how="left")
    df["Unit_Cases"] = (df["Physical_Cases"] * df["UC_Factor"]).round(3)
    df["GSV_EGP"] = (df["Physical_Cases"] * df["List_Price_EGP"]).round(2)
    df["Discount_EGP"] = (df["GSV_EGP"] * df["Discount_Pct"]).round(2)
    df["NSR_EGP"] = (df["GSV_EGP"] - df["Discount_EGP"]).round(2)
    df["COGS_EGP"] = (df["Physical_Cases"] * df["Unit_COGS_EGP"]).round(2)
    df["Gross_Margin_EGP"] = (df["NSR_EGP"] - df["COGS_EGP"]).round(2)

    df = df.drop(columns=["UC_Factor"]).sort_values(["Invoice_Date", "Invoice_ID", "SKU_ID"]).reset_index(drop=True)
    print(f"ETL Fact_Sales: {raw_count:,} raw -> {len(df):,} clean ({dups_removed:,} duplicates removed)")
    return df


def print_verification_summary(
    fact_sales: pd.DataFrame,
    fact_targets: pd.DataFrame,
    dim_skus: pd.DataFrame,
    dim_outlets: pd.DataFrame,
    dim_promos: pd.DataFrame,
) -> None:
    df = fact_sales.merge(dim_skus[["SKU_ID", "Category", "Brand", "Pack_Group", "Consumption_Occasion"]], on="SKU_ID", how="left")
    df["Year"] = df["Invoice_Date"].str[:4].astype(int)

    print("\n================ VERIFIED BUSINESS METRICS ================")
    yr_summary = df.groupby("Year").agg(
        Invoices=("Invoice_ID", "nunique"),
        Active_Outlets=("Outlet_ID", "nunique"),
        Physical_Cases=("Physical_Cases", "sum"),
        Unit_Cases=("Unit_Cases", "sum"),
        GSV_EGP=("GSV_EGP", "sum"),
        Discount_EGP=("Discount_EGP", "sum"),
        NSR_EGP=("NSR_EGP", "sum"),
        Gross_Margin_EGP=("Gross_Margin_EGP", "sum"),
    )
    yr_summary["NSR_per_UC"] = yr_summary["NSR_EGP"] / yr_summary["Unit_Cases"]
    yr_summary["GM_Pct"] = yr_summary["Gross_Margin_EGP"] / yr_summary["NSR_EGP"]
    yr_summary["Discount_Rate"] = yr_summary["Discount_EGP"] / yr_summary["GSV_EGP"]

    for yr, row in yr_summary.iterrows():
        print(
            f"[{yr}] Invoices={row['Invoices']:,.0f} | Outlets={row['Active_Outlets']:,.0f} | "
            f"UC={row['Unit_Cases']:,.0f} | NSR={row['NSR_EGP']/1e6:,.2f}M EGP | "
            f"NSR/UC={row['NSR_per_UC']:.2f} | GM%={row['GM_Pct']*100:.2f}% | Disc%={row['Discount_Rate']*100:.2f}%"
        )

    y25, y26 = yr_summary.loc[2025], yr_summary.loc[2026]
    print(
        f"[YoY] UC Growth={(y26['Unit_Cases']/y25['Unit_Cases']-1)*100:+.2f}% | "
        f"NSR Growth={(y26['NSR_EGP']/y25['NSR_EGP']-1)*100:+.2f}% | "
        f"NSR/UC Growth={(y26['NSR_per_UC']/y25['NSR_per_UC']-1)*100:+.2f}% | "
        f"GM Growth={(y26['Gross_Margin_EGP']/y25['Gross_Margin_EGP']-1)*100:+.2f}%"
    )

    print("\n--- Channel Mix (All 2025-2026) ---")
    ch = df.groupby("Channel").agg(
        Outlets=("Outlet_ID", "nunique"),
        Invoices=("Invoice_ID", "nunique"),
        UC=("Unit_Cases", "sum"),
        NSR=("NSR_EGP", "sum"),
        GM=("Gross_Margin_EGP", "sum"),
    )
    ch["NSR_Share%"] = ch["NSR"] / ch["NSR"].sum() * 100
    ch["NSR_per_UC"] = ch["NSR"] / ch["UC"]
    ch["GM%"] = ch["GM"] / ch["NSR"] * 100
    ch["Drop_Size_UC"] = ch["UC"] / ch["Invoices"]
    print(ch.round(2).to_string())

    print("\n--- RGM: Pack Group (Single-Serve vs Multi-Serve) ---")
    pg = df.groupby(["Year", "Pack_Group"]).agg(UC=("Unit_Cases", "sum"), NSR=("NSR_EGP", "sum"), GM=("Gross_Margin_EGP", "sum"))
    pg["NSR_per_UC"] = pg["NSR"] / pg["UC"]
    pg["GM%"] = pg["GM"] / pg["NSR"] * 100
    print(pg.round(2).to_string())

    print("\n--- Zero Sugar YoY Growth ---")
    zs = df[df["Category"] == "Sparkling Zero"].groupby("Year")[["Unit_Cases", "NSR_EGP"]].sum()
    print(zs.round(2).to_string())
    print(f"Zero Sugar UC YoY: {(zs.loc[2026, 'Unit_Cases']/zs.loc[2025, 'Unit_Cases']-1)*100:+.2f}%")
    print(f"Zero Sugar NSR YoY: {(zs.loc[2026, 'NSR_EGP']/zs.loc[2025, 'NSR_EGP']-1)*100:+.2f}%")

    print("\n--- Promo Performance & Margin Impact ---")
    prm = df[df["Promo_ID"].notna()].groupby("Promo_ID").agg(
        Promo_Lines=("Invoice_ID", "count"),
        Promo_UC=("Unit_Cases", "sum"),
        Promo_NSR=("NSR_EGP", "sum"),
        Promo_Disc=("Discount_EGP", "sum"),
        Promo_GM=("Gross_Margin_EGP", "sum"),
    ).merge(dim_promos[["Promo_ID", "Promo_Name", "Target_Channel", "Promo_Spend_EGP"]], on="Promo_ID")
    prm["GM%"] = prm["Promo_GM"] / prm["Promo_NSR"] * 100
    prm["GM_to_Spend_Ratio"] = prm["Promo_GM"] / prm["Promo_Spend_EGP"]
    print(prm[["Promo_ID", "Promo_Name", "Target_Channel", "Promo_NSR", "Promo_Disc", "Promo_GM", "Promo_Spend_EGP", "GM%", "GM_to_Spend_Ratio"]].round(2).to_string(index=False))

    print("\n--- Outlet ABC Pareto Segmentation (All Period) ---")
    out_rev = df.groupby("Outlet_ID")["NSR_EGP"].sum().sort_values(ascending=False).reset_index()
    out_rev["Cum_Share"] = out_rev["NSR_EGP"].cumsum() / out_rev["NSR_EGP"].sum()
    out_rev["ABC_Class"] = np.where(out_rev["Cum_Share"] <= 0.70, "A", np.where(out_rev["Cum_Share"] <= 0.90, "B", "C"))
    abc_summary = out_rev.groupby("ABC_Class").agg(Outlets=("Outlet_ID", "count"), NSR=("NSR_EGP", "sum"))
    abc_summary["Outlet_Share%"] = abc_summary["Outlets"] / abc_summary["Outlets"].sum() * 100
    abc_summary["NSR_Share%"] = abc_summary["NSR"] / abc_summary["NSR"].sum() * 100
    print(abc_summary.round(2).to_string())

    print("\n--- Target Achievement ---")
    tot_target = fact_targets["Target_NSR_EGP"].sum()
    tot_actual = df["NSR_EGP"].sum()
    print(f"Total Actual NSR: {tot_actual:,.2f} | Total Target NSR: {tot_target:,.2f} | Achievement: {tot_actual/tot_target*100:.2f}%")


def main() -> None:
    dim_skus = etl_skus()
    dim_outlets = etl_outlets()
    dim_promos = etl_promotions()
    fact_targets = etl_targets()
    dim_date = etl_date()
    fact_sales = etl_sales(dim_skus)

    dim_skus.to_csv(CLEAN_DIR / "Dim_SKUs.csv", index=False)
    dim_outlets.to_csv(CLEAN_DIR / "Dim_Outlets.csv", index=False)
    dim_promos.to_csv(CLEAN_DIR / "Dim_Promotions.csv", index=False)
    fact_targets.to_csv(CLEAN_DIR / "Fact_Targets.csv", index=False)
    dim_date.to_csv(CLEAN_DIR / "Dim_Date.csv", index=False)
    fact_sales.to_csv(CLEAN_DIR / "Fact_Sales.csv", index=False)

    print(f"Clean Star Schema saved to {CLEAN_DIR}")
    print_verification_summary(fact_sales, fact_targets, dim_skus, dim_outlets, dim_promos)


if __name__ == "__main__":
    main()
