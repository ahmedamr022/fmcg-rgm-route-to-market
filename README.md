# FMCG Beverage Commercial, RGM & Route-to-Market Analytics

Commercial analytics project built with **Excel**, **Power Query (M)**, and **Power BI (DAX + Star Schema)** modeling 24 months (2025-2026) of B2B beverage bottling and distribution operations in Egypt.

The analysis covers **400 active outlets** across 4 trade channels (`Modern Trade`, `Traditional Trade`, `Wholesale`, `HoReCa`) and 5 regions (`Greater Cairo`, `Alexandria`, `Delta`, `Canal`, `Upper Egypt`), focusing on profitable revenue growth rather than raw volume alone.

---

## Business Problems Addressed

1. **Revenue Quality (RGM):** Is Net Sales Revenue (NSR) growing faster than physical Unit Case volume, and how much of the growth comes from price vs. pack/category mix?
2. **Pack & Portfolio Economics:** How do Single-Serve (Immediate Consumption) and Zero Sugar packs compare against Multi-Serve (Future Consumption) in realization (`NSR/UC`) and Gross Margin?
3. **Trade Promotion Effectiveness:** Which promotional mechanics generate positive Gross Margin return on spend, and where are deep discounts eroding profitability?
4. **Route-to-Market Execution:** How concentrated is outlet revenue (Pareto ABC), how much uplift do company coolers drive, and where is small `Drop Size` hurting field efficiency?

---

## Key Commercial Findings (2025 vs. 2026)

| Metric | 2025 Actual | 2026 Actual | YoY Change |
|---|---:|---:|---:|
| **Volume (Unit Cases)** | 331,830 | 369,913 | **+11.48%** |
| **Net Sales Revenue (NSR)** | 58.54M EGP | 69.42M EGP | **+18.58%** |
| **NSR per Unit Case** | 176.41 EGP | 187.66 EGP | **+6.37%** |
| **Gross Margin (EGP)** | 23.61M EGP | 28.56M EGP | **+20.98%** |
| **Gross Margin %** | 40.33% | 41.15% | **+82 bps** |
| **Plan Achievement (2-Year)** | - | - | **97.45%** |

### What the Data Shows
- **Mix-Led Margin Expansion:** `Single-Serve` packs realized **243.31 EGP/UC** at **45.91% Gross Margin** in 2026, compared to **135.34 EGP/UC** at **33.10% GM** for `Multi-Serve`. Shifting Single-Serve volume share from 46.7% to 48.5%, combined with **+38.64% YoY NSR growth in Sparkling Zero**, lifted blended Gross Margin by 82 bps.
- **Channel Unit Economics:** `HoReCa` leads realization at **232.18 EGP/UC** (**45.69% GM**). `Traditional Trade` generates the highest order frequency (11,530 invoices across 2025-2026) but averages a small Drop Size (**10.97 UC/invoice**), pointing to high delivery cost per case.
- **Promotion Margin Leakage:** Deep Ramadan price-offs in Modern Trade (19-20% discount on Multi-Serve) drove seasonal volume spikes but compressed campaign Gross Margin to **17.85%** (**0.19x** GM-to-Spend ratio). By contrast, cooler activations in Traditional Trade (7% discount) and HoReCa patio programs (6% discount) delivered **44.3%-44.4% GM** and **4.46x-4.76x** GM-to-Spend returns.
- **Outlet Pareto Concentration:** **21.5% of outlets (86 Class A accounts)** account for **69.96% of total NSR**, while **58.0% (232 Class C outlets)** generate **10.09%**.

---

## Commercial Recommendations

1. **Reallocate Ramadan Trade Spend:** Cap Modern Trade Multi-Serve price-offs at 12-14% and shift part of the budget toward co-display bundles with high-margin Single-Serve or Juice SKUs to recover lost margin.
2. **Increase Traditional Trade Drop Size:** Introduce 3-SKU minimum mixed-case bundles in Class B/C Traditional Trade outlets to push Drop Size from ~11 UC toward 15+ UC per delivery.
3. **Prioritize Cooler & Zero Sugar Expansion:** Accelerate cooler placement in high-potential HoReCa and Tier A Traditional Trade accounts in Cairo, Alexandria, and Delta where Zero Sugar adoption is growing fastest.

---

## Repository Structure

```text
fmcg-rgm-route-to-market/
├── data/
│   ├── raw/                  # Raw DMS/ERP exports (mixed dates, duplicates, wide monthly budgets)
│   └── clean/                # Standardized Star Schema CSV tables
├── power_query/              # Modular Power Query (M) ETL scripts & custom cleaning functions
├── excel/
│   └── FMCG_RGM_Commercial_Workbook.xlsx   # Executive scorecard, RGM, Promo ROI & ABC sheets
├── power_bi/
│   ├── coca_cola_rgm_theme.json            # Custom Power BI report theme
│   ├── dax_measures.dax                    # Full DAX library (PVM bridge, TREATAS, Pareto ABC)
│   ├── data_model_schema.md                # Star Schema relationships & grain reference
│   └── dashboard_blueprint.md              # 4-page Power BI visual layout specification
├── screenshots/              # Power BI Desktop report captures (pending PBIX build)
└── scripts/
    ├── generate_raw_data.py                # Reproducible raw DMS dataset generator
    ├── etl_and_verify.py                   # Python ETL mirror & KPI reconciliation
    └── build_excel_workbook.py             # Automated Excel workbook builder
```

---

## Technical Implementation

### 1. Power Query (M) ETL (`power_query/`)
Raw exports in `data/raw/` contain typical DMS extraction issues handled cleanly in Power Query:
- **Reusable Functions (`01_Parameters_and_Helpers.m`):** `fxCleanText` whitespace normalization, `fxNormalizeChannel` / `fxNormalizeRegion` lookup standardization, and `fxParseMixedDate` parsing `yyyy-MM-dd`, `dd-MMM-yyyy`, and `yyyy/MM/dd` date formats.
- **Deduplication & Data Hygiene:** Removes 465 duplicate DMS sync rows on `(Invoice_ID, SKU_ID, Line_Type)`, filters `TEST-` and zero-quantity rows, keeps negative credit-note `Return` lines, and deduplicates `Dim_Outlets` prioritizing active sales reps over `REP-OLD`.
- **Unpivoting Wide Budgets (`06_Fact_Targets.m`):** Reshapes monthly `Jan..Dec` budget sheets into normalized fact rows using `Table.UnpivotOtherColumns`.

### 2. Star Schema & DAX (`power_bi/`)
- **Data Model:** `Fact_Sales` (46,534 clean invoice lines) and `Fact_Targets` connected to `Dim_Date`, `Dim_SKUs`, `Dim_Outlets`, and `Dim_Promotions` via single-direction `1:*` relationships (`TREATAS` propagates Region/Channel filters to targets without bi-directional ambiguity).
- **Price-Volume-Mix (PVM) Bridge:** Exact SKU-level DAX decomposition splitting YoY NSR variance into `Volume Effect`, `Price Effect`, and `Mix Effect`.
- **Dynamic Pareto ABC:** `Outlet Cumulative NSR %` and `Dynamic ABC Tier` recalculate dynamically under any slicer combination.

---

## Dashboard Preview

> *Power BI `.pbix` file and report screenshots (`screenshots/01_executive_overview.png` through `04_rtm_outlet_abc.png`) are being finalized and will be added in the next commit.*

<!-- Uncomment after adding Power BI Desktop screenshots:
| Executive Commercial Overview | RGM & Price-Pack-Mix |
|---|---|
| ![Executive Overview](screenshots/01_executive_overview.png) | ![RGM Price Pack Mix](screenshots/02_rgm_price_pack_mix.png) |

| Trade Promo ROI & Margin Leakage | Route-to-Market & Outlet ABC |
|---|---|
| ![Promo ROI](screenshots/03_promo_roi_margin.png) | ![RTM Outlet ABC](screenshots/04_rtm_outlet_abc.png) |
-->

---

## How to Reproduce Locally

```bash
pip install -r requirements.txt
python scripts/generate_raw_data.py
python scripts/etl_and_verify.py
python scripts/build_excel_workbook.py
```

For Power BI Desktop: import the M scripts from `power_query/` (or load `data/clean/*.csv`), apply relationships per `power_bi/data_model_schema.md`, load `power_bi/coca_cola_rgm_theme.json`, and add the measures from `power_bi/dax_measures.dax`.
