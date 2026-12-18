# Star Schema Data Model Specification

## 1. Architecture Overview
The model follows a strict **Star Schema** with two Fact tables (`Fact_Sales` at invoice-line grain and `Fact_Targets` at monthly Region-Channel grain) connected to four conformed Dimension tables.

```mermaid
erDiagram
    Dim_Date ||--o{ Fact_Sales : "Date -> Invoice_Date (1:*)"
    Dim_Date ||--o{ Fact_Targets : "Date -> Date (1:*)"
    Dim_SKUs ||--o{ Fact_Sales : "SKU_ID (1:*)"
    Dim_Outlets ||--o{ Fact_Sales : "Outlet_ID (1:*)"
    Dim_Promotions ||--o{ Fact_Sales : "Promo_ID (1:*)"
```

## 2. Table Grains & Relationships

| Table | Type | Grain | Primary Key |
|---|---|---|---|
| `Dim_Date` | Dimension | 1 row per calendar day (2025-01-01 to 2026-12-31) | `Date` |
| `Dim_SKUs` | Dimension | 1 row per SKU (26 SKUs: 25 active, 1 legacy) | `SKU_ID` |
| `Dim_Outlets` | Dimension | 1 row per retail/HoReCa/wholesale outlet (400 outlets) | `Outlet_ID` |
| `Dim_Promotions` | Dimension | 1 row per trade promotion campaign (13 promos) | `Promo_ID` |
| `Fact_Sales` | Fact | 1 row per invoice line item (`Invoice_ID` + `SKU_ID` + `Line_Type`) | Composite |
| `Fact_Targets` | Fact | 1 row per Month + Region + Channel | Composite |

### Relationship Rules in Power BI Model View
1. `Dim_Date[Date]` (1) -> `Fact_Sales[Invoice_Date]` (\*), **Single** cross-filter direction. Mark `Dim_Date` as the **Date Table**.
2. `Dim_Date[Date]` (1) -> `Fact_Targets[Date]` (\*), **Single** cross-filter direction.
3. `Dim_SKUs[SKU_ID]` (1) -> `Fact_Sales[SKU_ID]` (\*), **Single** cross-filter direction.
4. `Dim_Outlets[Outlet_ID]` (1) -> `Fact_Sales[Outlet_ID]` (\*), **Single** cross-filter direction.
5. `Dim_Promotions[Promo_ID]` (1) -> `Fact_Sales[Promo_ID]` (\*), **Single** cross-filter direction.
6. **Important:** Do NOT create bi-directional relationships between `Dim_Outlets` and `Fact_Targets`. The `[Target NSR (EGP)]` measure uses `TREATAS` to propagate `Dim_Outlets[Region]` and `Dim_Outlets[Channel]` filters cleanly onto `Fact_Targets`.
7. **Sort By Column:** In `Dim_Date`, set `Month_Short` and `Month_Name` to **Sort by Column -> `Month_Num`**, and `Year_Month` chronologically.
