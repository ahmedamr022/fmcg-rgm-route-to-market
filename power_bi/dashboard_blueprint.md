# Power BI 4-Page Executive Dashboard Blueprint

Theme file: [`coca_cola_rgm_theme.json`](./coca_cola_rgm_theme.json)  
Canvas: `16:9` (`1280 x 720`), Page Padding `16px`, Slicer Panel across top or left rail.

---

## Global Slicers (Synced Across All 4 Pages)
- `Dim_Date[Year]` (Tile slicer: 2025 / 2026)
- `Dim_Date[Season]` (Dropdown: Ramadan Peak, Summer Peak, Standard / Winter)
- `Dim_Outlets[Region]` (Dropdown)
- `Dim_Outlets[Channel]` (Dropdown)

---

## Page 1: Executive Commercial Overview
**Goal:** Answer "Are we hitting revenue & volume targets profitably, and which channels drive growth?"

1. **Top KPI Row (5 New Card Visuals with YoY Callout Labels):**
   - `Net Sales Revenue (NSR)` + `NSR YoY %` + `Target Achievement %`
   - `Volume (UC)` + `Volume YoY %`
   - `NSR per Unit Case` + `NSR per UC YoY %`
   - `Gross Margin %` + `Gross Margin YoY (bps)`
   - `Drop Size (UC per Invoice)` + `Active Outlets`
2. **Center Left (Line & Clustered Column Chart):**
   - X-axis: `Dim_Date[Year_Month]`
   - Column Values: `Net Sales Revenue (NSR)` vs `Target NSR (EGP)`
   - Line Value: `Gross Margin %`
3. **Center Right (Clustered Bar Chart):**
   - Y-axis: `Dim_Outlets[Channel]`
   - Values: `Net Sales Revenue (NSR)` & `Gross Margin (EGP)`
4. **Bottom Matrix (Channel & Region Scorecard):**
   - Rows: `Dim_Outlets[Channel]` > `Dim_Outlets[Region]`
   - Values: `Active Outlets`, `Volume (UC)`, `Net Sales Revenue (NSR)`, `NSR YoY %`, `NSR per Unit Case`, `Gross Margin %`, `Target Achievement %`

---

## Page 2: RGM & Price-Pack-Mix (PVM)
**Goal:** Prove that NSR grew faster than Volume (+18.6% vs +11.5%) due to mix shift toward Single-Serve & Zero Sugar.

1. **Top Left (Waterfall Chart — PVM Bridge):**
   - Visualizes `[NSR PY]` -> `[PVM - Volume Effect (EGP)]` -> `[PVM - Mix Effect (EGP)]` -> `[PVM - Price Effect (EGP)]` -> `[Net Sales Revenue (NSR)]`
   - *(Tip: Use a simple calculated bridge table or three KPI cards side-by-side showing Volume / Price / Mix contribution in EGP and % of YoY growth.)*
2. **Top Right (100% Stacked Column Chart):**
   - X-axis: `Dim_Date[Year]`
   - Legend: `Dim_SKUs[Pack_Group]` (`Single-Serve` vs `Multi-Serve`)
   - Values: `Volume (UC)` & `Net Sales Revenue (NSR)`
3. **Bottom Left (Scatter Chart — Portfolio Matrix):**
   - Details: `Dim_SKUs[SKU_Name]`
   - Legend: `Dim_SKUs[Category]`
   - X-axis: `NSR per Unit Case`
   - Y-axis: `Gross Margin %`
   - Size: `Volume (UC)`
4. **Bottom Right (Clustered Bar Chart):**
   - Y-axis: `Dim_SKUs[Category]`
   - Values: `NSR PY` vs `Net Sales Revenue (NSR)` (highlights `Sparkling Zero` +38.6% YoY growth).

---

## Page 3: Trade Marketing & Promo Effectiveness
**Goal:** Separate high-ROI activations from margin-eroding deep discounts.

1. **Top KPI Row (4 Cards):**
   - `Promo NSR (EGP)`, `Promo Share of NSR %`, `Promo Gross Margin %`, `Promo GM to Spend Ratio`
2. **Left (Scatter / Quadrant Chart):**
   - Details: `Dim_Promotions[Promo_Name]`
   - Legend: `Dim_Promotions[Target_Channel]`
   - X-axis: `Promo Spend (EGP)`
   - Y-axis: `Promo Gross Margin (EGP)`
   - Size: `Promo Volume (UC)`
   - Add constant line or reference ratio line to visually separate **Strong ROI** vs **Margin Leakage**.
3. **Right (Detailed Campaign Diagnostics Table):**
   - Columns: `Promo_Name`, `Target_Channel`, `Mechanic`, `Promo_Discount_Pct`, `Promo Spend (EGP)`, `Promo NSR (EGP)`, `Promo Gross Margin %`, `Promo GM to Spend Ratio`, `Promo ROI Status`
   - Conditional formatting on `Promo ROI Status` (Teal = Strong ROI, Amber = Watch, Crimson = Margin Leakage).

---

## Page 4: Route-to-Market & Outlet Pareto (ABC)
**Goal:** Identify top revenue outlets, cooler impact, and low drop-size routes.

1. **Top Left (KPI Cards):**
   - `Active Outlets`, `Total Invoices`, `Drop Size (UC per Invoice)`, `Cooler Penetration %`
2. **Center Left (Clustered Bar / Column — Cooler Uplift in Traditional Trade & HoReCa):**
   - Axis: `Dim_Outlets[Channel]`
   - Legend: `Dim_Outlets[Has_Company_Cooler]`
   - Values: `NSR per Active Outlet` & `Single-Serve UC Share %`
3. **Center Right (Sales Rep Leaderboard Matrix):**
   - Rows: `Dim_Outlets[Region]` > `Dim_Outlets[Sales_Rep_ID]`
   - Values: `Active Outlets`, `Drop Size (UC per Invoice)`, `Net Sales Revenue (NSR)`, `Gross Margin %`
4. **Bottom (Outlet ABC Pareto Table):**
   - Rows: `Dim_Outlets[Outlet_ID]`, `Outlet_Name`, `Channel`, `Region`
   - Values: `Net Sales Revenue (NSR)`, `Outlet Cumulative NSR %`, `Dynamic ABC Tier`, `Drop Size (UC per Invoice)`
   - Sorted by `Net Sales Revenue (NSR)` descending.
