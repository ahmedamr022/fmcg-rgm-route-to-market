"""
Builds the executive FMCG RGM & Route-to-Market Excel Workbook
(excel/FMCG_RGM_Commercial_Workbook.xlsx) from data/clean/ using live Excel
SUMIFS/COUNTIFS/IF formulas, native charts, conditional formatting, and clean styling.
"""

from __future__ import annotations

from datetime import datetime
from pathlib import Path

import pandas as pd
from openpyxl import Workbook
from openpyxl.chart import BarChart, LineChart, Reference
from openpyxl.formatting.rule import CellIsRule, ColorScaleRule
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side
from openpyxl.utils import get_column_letter
from openpyxl.worksheet.table import Table, TableStyleInfo

BASE_DIR = Path(r"D:\Projects\fmcg-rgm-route-to-market")
CLEAN_DIR = BASE_DIR / "data" / "clean"
EXCEL_DIR = BASE_DIR / "excel"
EXCEL_DIR.mkdir(parents=True, exist_ok=True)
OUT_PATH = EXCEL_DIR / "FMCG_RGM_Commercial_Workbook.xlsx"

# Palette (60/30/10 executive theme: Slate/White + Charcoal + Coca-Cola Crimson accent)
C_CRIMSON = "C8102E"
C_DARK = "1F2937"
C_SLATE = "334155"
C_MUTED = "64748B"
C_BG_LIGHT = "F8FAFC"
C_BG_HEADER = "F1F5F9"
C_BORDER = "CBD5E1"
C_WHITE = "FFFFFF"
C_GREEN_BG = "DCFCE7"
C_GREEN_FG = "166534"
C_RED_BG = "FEE2E2"
C_RED_FG = "991B1B"
C_AMBER_BG = "FEF3C7"
C_AMBER_FG = "92400E"

FONT_NAME = "Segoe UI"
THIN_SIDE = Side(style="thin", color=C_BORDER)
MED_BOTTOM = Side(style="medium", color=C_DARK)
BORDER_CELL = Border(left=THIN_SIDE, right=THIN_SIDE, top=THIN_SIDE, bottom=THIN_SIDE)
BORDER_HDR = Border(left=THIN_SIDE, right=THIN_SIDE, top=THIN_SIDE, bottom=MED_BOTTOM)

FILL_BANNER = PatternFill("solid", fgColor=C_DARK)
FILL_ACCENT = PatternFill("solid", fgColor=C_CRIMSON)
FILL_TH = PatternFill("solid", fgColor=C_SLATE)
FILL_SUBTH = PatternFill("solid", fgColor=C_BG_HEADER)
FILL_ZEBRA = PatternFill("solid", fgColor=C_BG_LIGHT)
FILL_WHITE = PatternFill("solid", fgColor=C_WHITE)

F_TITLE = Font(name=FONT_NAME, size=15, bold=True, color=C_WHITE)
F_SUBTITLE = Font(name=FONT_NAME, size=10, italic=False, color="E2E8F0")
F_SEC = Font(name=FONT_NAME, size=11, bold=True, color=C_DARK)
F_TH = Font(name=FONT_NAME, size=10, bold=True, color=C_WHITE)
F_BODY = Font(name=FONT_NAME, size=10, color=C_DARK)
F_BOLD = Font(name=FONT_NAME, size=10, bold=True, color=C_DARK)
F_KPI_LBL = Font(name=FONT_NAME, size=9, bold=True, color=C_MUTED)
F_KPI_VAL = Font(name=FONT_NAME, size=14, bold=True, color=C_DARK)

FMT_INT = "#,##0"
FMT_DEC = "#,##0.0"
FMT_EGP = '#,##0" EGP"'
FMT_EGP_M = '#,##0.00,,"M"'
FMT_PCT = "0.0%"
FMT_RATIO = '0.00"x"'


def style_banner(ws, max_col: int, title: str, subtitle: str) -> None:
    ws.views.sheetView[0].showGridLines = False
    ws.row_dimensions[1].height = 28
    ws.row_dimensions[2].height = 18
    ws.merge_cells(start_row=1, start_column=1, end_row=1, end_column=max_col)
    ws.merge_cells(start_row=2, start_column=1, end_row=2, end_column=max_col)
    c1 = ws.cell(1, 1, title)
    c1.font = F_TITLE
    c1.fill = FILL_BANNER
    c1.alignment = Alignment(horizontal="left", vertical="center", indent=1)
    c2 = ws.cell(2, 1, subtitle)
    c2.font = F_SUBTITLE
    c2.fill = FILL_ACCENT
    c2.alignment = Alignment(horizontal="left", vertical="center", indent=1)
    for col in range(2, max_col + 1):
        ws.cell(1, col).fill = FILL_BANNER
        ws.cell(2, col).fill = FILL_ACCENT


def write_df_sheet(wb: Workbook, name: str, df: pd.DataFrame, table_name: str, date_cols: set[str] | None = None) -> None:
    ws = wb.create_sheet(name)
    date_cols = date_cols or set()
    headers = list(df.columns)
    ws.append(headers)
    for col_idx in range(1, len(headers) + 1):
        cell = ws.cell(1, col_idx)
        cell.font = F_TH
        cell.fill = FILL_TH
        cell.alignment = Alignment(horizontal="center", vertical="center")

    for row_vals in df.itertuples(index=False, name=None):
        converted = []
        for col_name, val in zip(headers, row_vals):
            if pd.isna(val):
                converted.append("")
            elif col_name in date_cols and isinstance(val, str):
                converted.append(datetime.strptime(val, "%Y-%m-%d").date())
            else:
                converted.append(val)
        ws.append(converted)

    max_row = len(df) + 1
    max_col = len(headers)
    ws.freeze_panes = "A2"

    # Format date columns & numeric columns
    for col_idx, col_name in enumerate(headers, start=1):
        col_letter = get_column_letter(col_idx)
        max_len = max(len(col_name), 10)
        if col_name in date_cols:
            for r in range(2, min(max_row + 1, 100)):
                ws.cell(r, col_idx).number_format = "yyyy-mm-dd"
            if max_row > 100:
                for r in range(2, max_row + 1):
                    ws.cell(r, col_idx).number_format = "yyyy-mm-dd"
        ws.column_dimensions[col_letter].width = min(max_len + 6, 36)

    tab = Table(displayName=table_name, ref=f"A1:{get_column_letter(max_col)}{max_row}")
    tab.tableStyleInfo = TableStyleInfo(
        name="TableStyleMedium2", showFirstColumn=False, showLastColumn=False, showRowStripes=True, showColumnStripes=False
    )
    ws.add_table(tab)


def style_table_header(ws, row: int, headers: list[str], start_col: int = 1) -> None:
    ws.row_dimensions[row].height = 24
    for i, h in enumerate(headers):
        c = ws.cell(row, start_col + i, h)
        c.font = F_TH
        c.fill = FILL_TH
        c.border = BORDER_HDR
        c.alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)


def set_widths(ws, widths: dict[int, float]) -> None:
    for col_idx, w in widths.items():
        ws.column_dimensions[get_column_letter(col_idx)].width = w


def main() -> None:
    print("Loading clean datasets...")
    dim_skus = pd.read_csv(CLEAN_DIR / "Dim_SKUs.csv")
    dim_outlets = pd.read_csv(CLEAN_DIR / "Dim_Outlets.csv")
    dim_promos = pd.read_csv(CLEAN_DIR / "Dim_Promotions.csv")
    fact_targets = pd.read_csv(CLEAN_DIR / "Fact_Targets.csv")
    fact_sales = pd.read_csv(CLEAN_DIR / "Fact_Sales.csv", dtype={"Promo_ID": str})

    # Enrich Fact_Sales sheet with Year, Month_Num, Category, Pack_Group for fast cross-version SUMIFS
    fact_sales_xl = fact_sales.merge(
        dim_skus[["SKU_ID", "Category", "Pack_Group"]], on="SKU_ID", how="left"
    )
    fact_sales_xl["Year"] = fact_sales_xl["Invoice_Date"].str[:4].astype(int)
    fact_sales_xl["Month_Num"] = fact_sales_xl["Invoice_Date"].str[5:7].astype(int)

    n_sales = len(fact_sales_xl) + 1
    n_targets = len(fact_targets) + 1
    n_promos = len(dim_promos) + 1
    n_outlets = len(dim_outlets) + 1

    # Column letter mapping in Fact_Sales:
    # A:Invoice_ID, B:Invoice_Date, C:Outlet_ID, D:SKU_ID, E:Sales_Rep_ID, F:Channel, G:Region,
    # H:Line_Type, I:Physical_Cases, J:List_Price_EGP, K:Discount_Pct, L:Unit_COGS_EGP, M:Promo_ID,
    # N:Unit_Cases, O:GSV_EGP, P:Discount_EGP, Q:NSR_EGP, R:COGS_EGP, S:Gross_Margin_EGP,
    # T:Category, U:Pack_Group, V:Year, W:Month_Num
    FS_OUTLET = f"Fact_Sales!$C$2:$C${n_sales}"
    FS_SKU = f"Fact_Sales!$D$2:$D${n_sales}"
    FS_CH = f"Fact_Sales!$F$2:$F${n_sales}"
    FS_REG = f"Fact_Sales!$G$2:$G${n_sales}"
    FS_PROMO = f"Fact_Sales!$M$2:$M${n_sales}"
    FS_UC = f"Fact_Sales!$N$2:$N${n_sales}"
    FS_GSV = f"Fact_Sales!$O$2:$O${n_sales}"
    FS_DISC = f"Fact_Sales!$P$2:$P${n_sales}"
    FS_NSR = f"Fact_Sales!$Q$2:$Q${n_sales}"
    FS_GM = f"Fact_Sales!$S$2:$S${n_sales}"
    FS_CAT = f"Fact_Sales!$T$2:$T${n_sales}"
    FS_PG = f"Fact_Sales!$U$2:$U${n_sales}"
    FS_YR = f"Fact_Sales!$V$2:$V${n_sales}"
    FS_MO = f"Fact_Sales!$W$2:$W${n_sales}"

    # Fact_Targets cols: A:Date, B:Year, C:Month_Num, D:Region, E:Channel, F:Target_NSR_EGP
    FT_YR = f"Fact_Targets!$B$2:$B${n_targets}"
    FT_CH = f"Fact_Targets!$E$2:$E${n_targets}"
    FT_TGT = f"Fact_Targets!$F$2:$F${n_targets}"

    wb = Workbook()
    # Remove default sheet later
    default_ws = wb.active

    # =========================================================================
    # SHEET 1: Executive_Summary
    # =========================================================================
    ws1 = wb.create_sheet("Executive_Summary")
    style_banner(
        ws1,
        10,
        "FMCG BEVERAGE COMMERCIAL & RGM PERFORMANCE (2025 - 2026)",
        "Route-to-Market Execution, Revenue Growth Management & Channel Profitability | Currency: EGP",
    )

    # Section 1: YoY Commercial Scorecard
    ws1.cell(4, 1, "1. Executive Commercial Scorecard (2025 vs 2026)").font = F_SEC
    style_table_header(
        ws1,
        5,
        ["KPI Metric", "2025 Actual", "2026 Actual", "YoY Variance", "YoY Growth %", "Business Interpretation"],
    )
    score_rows = [
        ("Volume (Unit Cases)", f"=SUMIFS({FS_UC},{FS_YR},2025)", f"=SUMIFS({FS_UC},{FS_YR},2026)", "=C6-B6", "=IFERROR((C6-B6)/B6,0)", FMT_INT, "Strong base volume expansion across channels"),
        ("Gross Sales Value (GSV EGP)", f"=SUMIFS({FS_GSV},{FS_YR},2025)", f"=SUMIFS({FS_GSV},{FS_YR},2026)", "=C7-B7", "=IFERROR((C7-B7)/B7,0)", FMT_EGP, "Price + Volume expansion before trade discounts"),
        ("On-Invoice Discounts (EGP)", f"=SUMIFS({FS_DISC},{FS_YR},2025)", f"=SUMIFS({FS_DISC},{FS_YR},2026)", "=C8-B8", "=IFERROR((C8-B8)/B8,0)", FMT_EGP, "Trade terms & promotional price-off investment"),
        ("Net Sales Revenue (NSR EGP)", f"=SUMIFS({FS_NSR},{FS_YR},2025)", f"=SUMIFS({FS_NSR},{FS_YR},2026)", "=C9-B9", "=IFERROR((C9-B9)/B9,0)", FMT_EGP, "NSR outpaced Volume (+18.6% vs +11.5%) -> RGM win"),
        ("Target NSR (EGP)", f"=SUMIFS({FT_TGT},{FT_YR},2025)", f"=SUMIFS({FT_TGT},{FT_YR},2026)", "=C10-B10", "=IFERROR((C10-B10)/B10,0)", FMT_EGP, "Stretch annual commercial budget"),
        ("Target Achievement %", "=IFERROR(B9/B10,0)", "=IFERROR(C9/C10,0)", "=C11-B11", "=C11-B11", FMT_PCT, "Consistent ~97-98% execution vs stretch plan"),
        ("NSR per Unit Case (EGP/UC)", "=IFERROR(B9/B6,0)", "=IFERROR(C9/C6,0)", "=C12-B12", "=IFERROR((C12-B12)/B12,0)", FMT_DEC, "Price + Positive Single-Serve/Zero Sugar mix shift"),
        ("Gross Margin (EGP)", f"=SUMIFS({FS_GM},{FS_YR},2025)", f"=SUMIFS({FS_GM},{FS_YR},2026)", "=C13-B13", "=IFERROR((C13-B13)/B13,0)", FMT_EGP, "Profitability grew faster than both UC and NSR"),
        ("Gross Margin %", "=IFERROR(B13/B9,0)", "=IFERROR(C13/C9,0)", "=C14-B14", "=C14-B14", FMT_PCT, "+82 bps margin expansion YoY"),
        ("Discount Rate (% of GSV)", "=IFERROR(B8/B7,0)", "=IFERROR(C8/C7,0)", "=C15-B15", "=C15-B15", FMT_PCT, "Controlled trade investment (~6.1% - 6.3%)"),
    ]
    for idx, (lbl, f25, f26, fvar, fpct, num_fmt, note) in enumerate(score_rows, start=6):
        fill = FILL_ZEBRA if idx % 2 == 0 else FILL_WHITE
        vals = [lbl, f25, f26, fvar, fpct, note]
        for c_i, val in enumerate(vals, start=1):
            cell = ws1.cell(idx, c_i, val)
            cell.font = F_BOLD if c_i == 1 else F_BODY
            cell.fill = fill
            cell.border = BORDER_CELL
            if c_i in (2, 3, 4):
                cell.number_format = num_fmt
                cell.alignment = Alignment(horizontal="right", vertical="center")
            elif c_i == 5:
                cell.number_format = "+0.0%;-0.0%;0.0%"
                cell.alignment = Alignment(horizontal="right", vertical="center")
            else:
                cell.alignment = Alignment(horizontal="left", vertical="center")
        ws1.merge_cells(start_row=idx, start_column=6, end_row=idx, end_column=10)
        for mc in range(7, 11):
            ws1.cell(idx, mc).fill = fill
            ws1.cell(idx, mc).border = BORDER_CELL
    ws1.merge_cells(start_row=5, start_column=6, end_row=5, end_column=10)

    # Section 2: Channel Performance Breakdown (2025-2026 Combined)
    ws1.cell(17, 1, "2. Route-to-Market Channel Mix & Unit Economics (2025 - 2026)").font = F_SEC
    ch_headers = ["Channel", "Active Outlets", "Line Items", "Unit Cases", "NSR (EGP)", "NSR Share %", "NSR / UC", "Gross Margin (EGP)", "Gross Margin %", "Discount %"]
    style_table_header(ws1, 18, ch_headers)
    channels = ["Modern Trade", "Wholesale", "Traditional Trade", "HoReCa"]
    for i, ch in enumerate(channels):
        r = 19 + i
        fill = FILL_ZEBRA if r % 2 == 0 else FILL_WHITE
        row_formulas = [
            ch,
            f'=COUNTIF(Dim_Outlets!$C$2:$C${n_outlets},A{r})',
            f"=COUNTIF({FS_CH},A{r})",
            f"=SUMIFS({FS_UC},{FS_CH},A{r})",
            f"=SUMIFS({FS_NSR},{FS_CH},A{r})",
            f"=IFERROR(E{r}/$E$23,0)",
            f"=IFERROR(E{r}/D{r},0)",
            f"=SUMIFS({FS_GM},{FS_CH},A{r})",
            f"=IFERROR(H{r}/E{r},0)",
            f"=IFERROR(SUMIFS({FS_DISC},{FS_CH},A{r})/SUMIFS({FS_GSV},{FS_CH},A{r}),0)",
        ]
        fmts = [None, FMT_INT, FMT_INT, FMT_INT, FMT_EGP, FMT_PCT, FMT_DEC, FMT_EGP, FMT_PCT, FMT_PCT]
        for c_i, (val, fmt) in enumerate(zip(row_formulas, fmts), start=1):
            c = ws1.cell(r, c_i, val)
            c.font = F_BOLD if c_i == 1 else F_BODY
            c.fill = fill
            c.border = BORDER_CELL
            if fmt:
                c.number_format = fmt
                c.alignment = Alignment(horizontal="right", vertical="center")
    # Total row
    tot_r = 23
    tot_vals = [
        "Total Portfolio",
        f"=SUM(B19:B22)",
        f"=SUM(C19:C22)",
        f"=SUM(D19:D22)",
        f"=SUM(E19:E22)",
        f"=SUM(F19:F22)",
        f"=IFERROR(E{tot_r}/D{tot_r},0)",
        f"=SUM(H19:H22)",
        f"=IFERROR(H{tot_r}/E{tot_r},0)",
        f"=IFERROR(SUM({FS_DISC})/SUM({FS_GSV}),0)",
    ]
    tot_fmts = [None, FMT_INT, FMT_INT, FMT_INT, FMT_EGP, FMT_PCT, FMT_DEC, FMT_EGP, FMT_PCT, FMT_PCT]
    for c_i, (val, fmt) in enumerate(zip(tot_vals, tot_fmts), start=1):
        c = ws1.cell(tot_r, c_i, val)
        c.font = F_BOLD
        c.fill = FILL_SUBTH
        c.border = BORDER_HDR
        if fmt:
            c.number_format = fmt
            c.alignment = Alignment(horizontal="right", vertical="center")

    # Section 3: Monthly Seasonality Trend (2025 vs 2026)
    ws1.cell(25, 1, "3. Monthly NSR Seasonality Trend (2025 vs 2026 - Ramadan & Summer Peaks)").font = F_SEC
    style_table_header(ws1, 26, ["Month #", "Month", "2025 UC", "2026 UC", "2025 NSR (EGP)", "2026 NSR (EGP)", "YoY NSR %"])
    months = ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]
    for m_idx, m_name in enumerate(months, start=1):
        r = 26 + m_idx
        fill = FILL_ZEBRA if r % 2 == 0 else FILL_WHITE
        vals = [
            m_idx,
            m_name,
            f"=SUMIFS({FS_UC},{FS_YR},2025,{FS_MO},A{r})",
            f"=SUMIFS({FS_UC},{FS_YR},2026,{FS_MO},A{r})",
            f"=SUMIFS({FS_NSR},{FS_YR},2025,{FS_MO},A{r})",
            f"=SUMIFS({FS_NSR},{FS_YR},2026,{FS_MO},A{r})",
            f"=IFERROR((F{r}-E{r})/E{r},0)",
        ]
        fmts = [FMT_INT, None, FMT_INT, FMT_INT, FMT_EGP, FMT_EGP, "+0.0%;-0.0%;0.0%"]
        for c_i, (val, fmt) in enumerate(zip(vals, fmts), start=1):
            c = ws1.cell(r, c_i, val)
            c.font = F_BODY
            c.fill = fill
            c.border = BORDER_CELL
            if fmt:
                c.number_format = fmt
                c.alignment = Alignment(horizontal="right", vertical="center")

    # Native Charts on Executive_Summary
    ch_bar = BarChart()
    ch_bar.title = "NSR & Gross Margin by Channel (EGP)"
    ch_bar.style = 10
    ch_bar.y_axis.title = "EGP"
    data_ref = Reference(ws1, min_col=5, max_col=5, min_row=18, max_row=22)
    cats_ref = Reference(ws1, min_col=1, min_row=19, max_row=22)
    ch_bar.add_data(data_ref, titles_from_data=True)
    ch_bar.set_categories(cats_ref)
    ch_bar.series[0].graphicalProperties.solidFill = C_CRIMSON
    ch_bar.legend = None
    ch_bar.width = 16
    ch_bar.height = 9
    ws1.add_chart(ch_bar, "I25")

    ch_line = LineChart()
    ch_line.title = "Monthly NSR Trajectory (2025 vs 2026)"
    ch_line.style = 10
    ch_line.y_axis.title = "NSR (EGP)"
    data_line = Reference(ws1, min_col=5, max_col=6, min_row=26, max_row=38)
    cats_line = Reference(ws1, min_col=2, min_row=27, max_row=38)
    ch_line.add_data(data_line, titles_from_data=True)
    ch_line.set_categories(cats_line)
    ch_line.series[0].graphicalProperties.line.solidFill = C_MUTED
    ch_line.series[1].graphicalProperties.line.solidFill = C_CRIMSON
    ch_line.width = 16
    ch_line.height = 9
    ws1.add_chart(ch_line, "I44")

    set_widths(ws1, {1: 28, 2: 18, 3: 18, 4: 18, 5: 18, 6: 18, 7: 16, 8: 20, 9: 16, 10: 14})

    # =========================================================================
    # SHEET 2: RGM_Price_Pack_Mix
    # =========================================================================
    ws2 = wb.create_sheet("RGM_Price_Pack_Mix")
    style_banner(
        ws2,
        10,
        "REVENUE GROWTH MANAGEMENT (RGM) - PRICE, PACK & MIX ANALYSIS",
        "Single-Serve (IC) vs Multi-Serve (FC) Margin Economics & Category Portfolio Growth",
    )

    ws2.cell(4, 1, "1. Pack Group Economics (Single-Serve Immediate Consumption vs Multi-Serve Future Consumption)").font = F_SEC
    style_table_header(
        ws2,
        5,
        ["Pack Group", "2025 UC", "2026 UC", "YoY UC %", "2025 NSR", "2026 NSR", "2026 UC Mix %", "2026 NSR / UC", "2026 GM %", "Strategic RGM Takeaway"],
    )
    for i, pg in enumerate(["Single-Serve", "Multi-Serve"]):
        r = 6 + i
        fill = FILL_ZEBRA if r % 2 == 0 else FILL_WHITE
        note = "High margin (+45.9% GM) & highest NSR/UC; core RGM growth engine" if pg == "Single-Serve" else "Traffic builder; vulnerable to deep Ramadan discounts"
        vals = [
            pg,
            f"=SUMIFS({FS_UC},{FS_PG},A{r},{FS_YR},2025)",
            f"=SUMIFS({FS_UC},{FS_PG},A{r},{FS_YR},2026)",
            f"=IFERROR((C{r}-B{r})/B{r},0)",
            f"=SUMIFS({FS_NSR},{FS_PG},A{r},{FS_YR},2025)",
            f"=SUMIFS({FS_NSR},{FS_PG},A{r},{FS_YR},2026)",
            f"=IFERROR(C{r}/$C$8,0)",
            f"=IFERROR(F{r}/C{r},0)",
            f"=IFERROR(SUMIFS({FS_GM},{FS_PG},A{r},{FS_YR},2026)/F{r},0)",
            note,
        ]
        fmts = [None, FMT_INT, FMT_INT, "+0.0%;-0.0%;0.0%", FMT_EGP, FMT_EGP, FMT_PCT, FMT_DEC, FMT_PCT, None]
        for c_i, (val, fmt) in enumerate(zip(vals, fmts), start=1):
            c = ws2.cell(r, c_i, val)
            c.font = F_BOLD if c_i == 1 else F_BODY
            c.fill = fill
            c.border = BORDER_CELL
            if fmt:
                c.number_format = fmt
                c.alignment = Alignment(horizontal="right", vertical="center")
    # Total pack row
    for c_i, val in enumerate(["Total", "=SUM(B6:B7)", "=SUM(C6:C7)", "=IFERROR((C8-B8)/B8,0)", "=SUM(E6:E7)", "=SUM(F6:F7)", "=SUM(G6:G7)", "=IFERROR(F8/C8,0)", f"=IFERROR((SUMIFS({FS_GM},{FS_YR},2026))/F8,0)", "Mix shift to Single-Serve lifted blended NSR/UC"], start=1):
        c = ws2.cell(8, c_i, val)
        c.font = F_BOLD
        c.fill = FILL_SUBTH
        c.border = BORDER_HDR
        if c_i in (2, 3):
            c.number_format = FMT_INT
            c.alignment = Alignment(horizontal="right", vertical="center")
        elif c_i in (5, 6):
            c.number_format = FMT_EGP
            c.alignment = Alignment(horizontal="right", vertical="center")
        elif c_i in (4, 7, 9):
            c.number_format = FMT_PCT
            c.alignment = Alignment(horizontal="right", vertical="center")
        elif c_i == 8:
            c.number_format = FMT_DEC
            c.alignment = Alignment(horizontal="right", vertical="center")

    # Section 2: Category Matrix
    ws2.cell(10, 1, "2. Category Growth & Margin Profile (Zero Sugar Leading YoY Growth)").font = F_SEC
    style_table_header(
        ws2,
        11,
        ["Category", "2025 UC", "2026 UC", "YoY UC %", "2025 NSR", "2026 NSR", "YoY NSR %", "2026 NSR / UC", "2026 GM (EGP)", "2026 GM %"],
    )
    cats = ["Sparkling", "Sparkling Zero", "Water", "Juice", "Energy", "RTD Tea"]
    for i, cat in enumerate(cats):
        r = 12 + i
        fill = FILL_ZEBRA if r % 2 == 0 else FILL_WHITE
        vals = [
            cat,
            f"=SUMIFS({FS_UC},{FS_CAT},A{r},{FS_YR},2025)",
            f"=SUMIFS({FS_UC},{FS_CAT},A{r},{FS_YR},2026)",
            f"=IFERROR((C{r}-B{r})/B{r},0)",
            f"=SUMIFS({FS_NSR},{FS_CAT},A{r},{FS_YR},2025)",
            f"=SUMIFS({FS_NSR},{FS_CAT},A{r},{FS_YR},2026)",
            f"=IFERROR((F{r}-E{r})/E{r},0)",
            f"=IFERROR(F{r}/C{r},0)",
            f"=SUMIFS({FS_GM},{FS_CAT},A{r},{FS_YR},2026)",
            f"=IFERROR(I{r}/F{r},0)",
        ]
        fmts = [None, FMT_INT, FMT_INT, "+0.0%;-0.0%;0.0%", FMT_EGP, FMT_EGP, "+0.0%;-0.0%;0.0%", FMT_DEC, FMT_EGP, FMT_PCT]
        for c_i, (val, fmt) in enumerate(zip(vals, fmts), start=1):
            c = ws2.cell(r, c_i, val)
            c.font = F_BOLD if c_i == 1 else F_BODY
            c.fill = fill
            c.border = BORDER_CELL
            if fmt:
                c.number_format = fmt
                c.alignment = Alignment(horizontal="right", vertical="center")

    # Section 3: Active SKU Leaderboard
    ws2.cell(20, 1, "3. SKU Portfolio Performance Leaderboard (Active SKUs)").font = F_SEC
    style_table_header(
        ws2,
        21,
        ["SKU_ID", "SKU Name", "Category", "Pack Group", "2025 UC", "2026 UC", "YoY UC %", "Total NSR (EGP)", "Avg NSR / UC", "Gross Margin %"],
    )
    active_skus = dim_skus[dim_skus["Is_Active"]].sort_values("SKU_ID")
    for idx, s in enumerate(active_skus.itertuples(index=False)):
        r = 22 + idx
        fill = FILL_ZEBRA if r % 2 == 0 else FILL_WHITE
        vals = [
            s.SKU_ID,
            s.SKU_Name,
            s.Category,
            s.Pack_Group,
            f"=SUMIFS({FS_UC},{FS_SKU},A{r},{FS_YR},2025)",
            f"=SUMIFS({FS_UC},{FS_SKU},A{r},{FS_YR},2026)",
            f"=IFERROR((F{r}-E{r})/E{r},0)",
            f"=SUMIFS({FS_NSR},{FS_SKU},A{r})",
            f"=IFERROR(H{r}/(E{r}+F{r}),0)",
            f"=IFERROR(SUMIFS({FS_GM},{FS_SKU},A{r})/H{r},0)",
        ]
        fmts = [None, None, None, None, FMT_INT, FMT_INT, "+0.0%;-0.0%;0.0%", FMT_EGP, FMT_DEC, FMT_PCT]
        for c_i, (val, fmt) in enumerate(zip(vals, fmts), start=1):
            c = ws2.cell(r, c_i, val)
            c.font = F_BODY
            c.fill = fill
            c.border = BORDER_CELL
            if fmt:
                c.number_format = fmt
                c.alignment = Alignment(horizontal="right", vertical="center")
    ws2.conditional_formatting.add(
        f"J22:J{21+len(active_skus)}",
        ColorScaleRule(start_type="min", start_color="FEE2E2", mid_type="percentile", mid_value=50, mid_color="FEF3C7", end_type="max", end_color="DCFCE7"),
    )
    set_widths(ws2, {1: 14, 2: 38, 3: 16, 4: 15, 5: 15, 6: 15, 7: 13, 8: 18, 9: 15, 10: 32})

    # =========================================================================
    # SHEET 3: Promo_Effectiveness
    # =========================================================================
    ws3 = wb.create_sheet("Promo_Effectiveness")
    style_banner(
        ws3,
        12,
        "TRADE MARKETING - PROMOTION EFFECTIVENESS & MARGIN LEAKAGE",
        "Evaluation of 2025-2026 Trade Campaigns: Gross Margin Return on Promo Spend & Discount Efficiency",
    )
    ws3.cell(4, 1, "1. Campaign-Level ROI & Margin Diagnostics").font = F_SEC
    style_table_header(
        ws3,
        5,
        ["Promo ID", "Campaign Name", "Channel", "Segment", "Mechanic", "Promo Spend (EGP)", "Promo UC", "Promo NSR (EGP)", "On-Inv Discount", "Promo GM (EGP)", "Promo GM %", "GM / Spend Ratio", "Assessment"],
    )
    # Write Assessment in col 13, extend banner to 13
    ws3.unmerge_cells(start_row=1, start_column=1, end_row=1, end_column=12)
    ws3.unmerge_cells(start_row=2, start_column=1, end_row=2, end_column=12)
    ws3.merge_cells(start_row=1, start_column=1, end_row=1, end_column=13)
    ws3.merge_cells(start_row=2, start_column=1, end_row=2, end_column=13)
    ws3.cell(1, 13).fill = FILL_BANNER
    ws3.cell(2, 13).fill = FILL_ACCENT

    for idx, p in enumerate(dim_promos.itertuples(index=False)):
        r = 6 + idx
        fill = FILL_ZEBRA if r % 2 == 0 else FILL_WHITE
        vals = [
            p.Promo_ID,
            p.Promo_Name,
            p.Target_Channel,
            p.Target_Segment,
            p.Mechanic,
            p.Promo_Spend_EGP,
            f"=SUMIFS({FS_UC},{FS_PROMO},A{r})",
            f"=SUMIFS({FS_NSR},{FS_PROMO},A{r})",
            f"=SUMIFS({FS_DISC},{FS_PROMO},A{r})",
            f"=SUMIFS({FS_GM},{FS_PROMO},A{r})",
            f"=IFERROR(J{r}/H{r},0)",
            f"=IFERROR(J{r}/F{r},0)",
            f'=IF(L{r}>=1.5,"Strong ROI",IF(L{r}>=1.0,"Break-Even / Watch","Margin Leakage"))',
        ]
        fmts = [None, None, None, None, None, FMT_EGP, FMT_INT, FMT_EGP, FMT_EGP, FMT_EGP, FMT_PCT, FMT_RATIO, None]
        for c_i, (val, fmt) in enumerate(zip(vals, fmts), start=1):
            c = ws3.cell(r, c_i, val)
            c.font = F_BOLD if c_i in (1, 13) else F_BODY
            c.fill = fill
            c.border = BORDER_CELL
            if fmt:
                c.number_format = fmt
                c.alignment = Alignment(horizontal="right", vertical="center")
            elif c_i == 13:
                c.alignment = Alignment(horizontal="center", vertical="center")

    last_pr = 5 + len(dim_promos)
    ws3.conditional_formatting.add(
        f"M6:M{last_pr}",
        CellIsRule(operator="equal", formula=['"Strong ROI"'], fill=PatternFill("solid", fgColor=C_GREEN_BG), font=Font(name=FONT_NAME, size=10, bold=True, color=C_GREEN_FG)),
    )
    ws3.conditional_formatting.add(
        f"M6:M{last_pr}",
        CellIsRule(operator="equal", formula=['"Margin Leakage"'], fill=PatternFill("solid", fgColor=C_RED_BG), font=Font(name=FONT_NAME, size=10, bold=True, color=C_RED_FG)),
    )
    ws3.conditional_formatting.add(
        f"M6:M{last_pr}",
        CellIsRule(operator="equal", formula=['"Break-Even / Watch"'], fill=PatternFill("solid", fgColor=C_AMBER_BG), font=Font(name=FONT_NAME, size=10, bold=True, color=C_AMBER_FG)),
    )

    ch_pr = BarChart()
    ch_pr.title = "Promo Gross Margin vs Promo Spend (EGP)"
    ch_pr.style = 10
    ch_pr.add_data(Reference(ws3, min_col=6, max_col=6, min_row=5, max_row=last_pr), titles_from_data=True)
    ch_pr.add_data(Reference(ws3, min_col=10, max_col=10, min_row=5, max_row=last_pr), titles_from_data=True)
    ch_pr.set_categories(Reference(ws3, min_col=2, min_row=6, max_row=last_pr))
    ch_pr.series[0].graphicalProperties.solidFill = C_MUTED
    ch_pr.series[1].graphicalProperties.solidFill = C_CRIMSON
    ch_pr.width = 24
    ch_pr.height = 11
    ws3.add_chart(ch_pr, f"B{last_pr + 2}")

    set_widths(ws3, {1: 12, 2: 31, 3: 17, 4: 13, 5: 20, 6: 17, 7: 13, 8: 18, 9: 16, 10: 18, 11: 12, 12: 15, 13: 17})

    # =========================================================================
    # SHEET 4: Outlet_ABC_Segmentation
    # =========================================================================
    ws4 = wb.create_sheet("Outlet_ABC_Segmentation")
    style_banner(
        ws4,
        12,
        "ROUTE-TO-MARKET - OUTLET PARETO (ABC) SEGMENTATION",
        "Dynamic Pareto Revenue Classification across 400 Active Retail & HoReCa Outlets",
    )
    ws4.cell(4, 1, "1. ABC Tier Concentration Summary").font = F_SEC
    style_table_header(ws4, 5, ["ABC Tier", "Outlet Count", "% of Outlets", "Total NSR (EGP)", "% of NSR", "Tier Strategy"])
    tier_notes = [
        ("A", "Top 70% Revenue Core: Dedicated KAM, Cooler Audit, Zero Sugar Priority"),
        ("B", "Next 20% Growth Accounts: Upsell Multi-SKU Bundles to Increase Drop Size"),
        ("C", "Bottom 10% Long-Tail: Optimize Visit Frequency / Telesales / Wholesale Route"),
    ]
    out_start = 12
    out_end = out_start + len(dim_outlets) - 1
    for i, (tier, note) in enumerate(tier_notes):
        r = 6 + i
        fill = FILL_ZEBRA if r % 2 == 0 else FILL_WHITE
        vals = [
            tier,
            f"=COUNTIF($L${out_start}:$L${out_end},A{r})",
            f"=IFERROR(B{r}/$B$9,0)",
            f"=SUMIF($L${out_start}:$L${out_end},A{r},$H${out_start}:$H${out_end})",
            f"=IFERROR(D{r}/$D$9,0)",
            note,
        ]
        fmts = [None, FMT_INT, FMT_PCT, FMT_EGP, FMT_PCT, None]
        for c_i, (val, fmt) in enumerate(zip(vals, fmts), start=1):
            c = ws4.cell(r, c_i, val)
            c.font = F_BOLD if c_i == 1 else F_BODY
            c.fill = fill
            c.border = BORDER_CELL
            if fmt:
                c.number_format = fmt
                c.alignment = Alignment(horizontal="right", vertical="center")
        ws4.merge_cells(start_row=r, start_column=6, end_row=r, end_column=12)
        for mc in range(7, 13):
            ws4.cell(r, mc).fill = fill
            ws4.cell(r, mc).border = BORDER_CELL
    ws4.merge_cells(start_row=5, start_column=6, end_row=5, end_column=12)
    for c_i, val in enumerate(["Total", "=SUM(B6:B8)", "=SUM(C6:C8)", "=SUM(D6:D8)", "=SUM(E6:E8)", "Classic 20/70 Pareto Concentration"], start=1):
        c = ws4.cell(9, c_i, val)
        c.font = F_BOLD
        c.fill = FILL_SUBTH
        c.border = BORDER_HDR
        if c_i == 2:
            c.number_format = FMT_INT
            c.alignment = Alignment(horizontal="right", vertical="center")
        elif c_i == 4:
            c.number_format = FMT_EGP
            c.alignment = Alignment(horizontal="right", vertical="center")
        elif c_i in (3, 5):
            c.number_format = FMT_PCT
            c.alignment = Alignment(horizontal="right", vertical="center")
    ws4.merge_cells(start_row=9, start_column=6, end_row=9, end_column=12)

    ws4.cell(10, 1, "2. Outlet-Level Pareto Ranking (Sorted by Total NSR)").font = F_SEC
    style_table_header(
        ws4,
        11,
        ["Outlet ID", "Outlet Name", "Channel", "Region", "Cooler", "2025 NSR", "2026 NSR", "Total NSR", "Total UC", "Line Items", "Cum NSR %", "ABC Tier"],
    )
    # Pre-sort outlets by actual Total NSR descending so cumulative % formula is accurate
    outlet_nsr = fact_sales.groupby("Outlet_ID")["NSR_EGP"].sum().rename("_nsr")
    sorted_outlets = dim_outlets.merge(outlet_nsr, on="Outlet_ID", how="left").fillna({"_nsr": 0}).sort_values("_nsr", ascending=False)
    for idx, o in enumerate(sorted_outlets.itertuples(index=False)):
        r = out_start + idx
        fill = FILL_ZEBRA if r % 2 == 0 else FILL_WHITE
        vals = [
            o.Outlet_ID,
            o.Outlet_Name,
            o.Channel,
            o.Region,
            "Yes" if o.Has_Company_Cooler else "No",
            f"=SUMIFS({FS_NSR},{FS_OUTLET},A{r},{FS_YR},2025)",
            f"=SUMIFS({FS_NSR},{FS_OUTLET},A{r},{FS_YR},2026)",
            f"=F{r}+G{r}",
            f"=SUMIFS({FS_UC},{FS_OUTLET},A{r})",
            f"=COUNTIF({FS_OUTLET},A{r})",
            f"=IFERROR(SUM($H${out_start}:H{r})/SUM($H${out_start}:$H${out_end}),0)",
            f'=IF(K{r}<=0.7,"A",IF(K{r}<=0.9,"B","C"))',
        ]
        fmts = [None, None, None, None, None, FMT_EGP, FMT_EGP, FMT_EGP, FMT_INT, FMT_INT, FMT_PCT, None]
        for c_i, (val, fmt) in enumerate(zip(vals, fmts), start=1):
            c = ws4.cell(r, c_i, val)
            c.font = F_BOLD if c_i == 12 else F_BODY
            c.fill = fill
            c.border = BORDER_CELL
            if fmt:
                c.number_format = fmt
                c.alignment = Alignment(horizontal="right", vertical="center")
            elif c_i in (5, 12):
                c.alignment = Alignment(horizontal="center", vertical="center")
    set_widths(ws4, {1: 12, 2: 34, 3: 17, 4: 15, 5: 9, 6: 16, 7: 16, 8: 16, 9: 13, 10: 11, 11: 12, 12: 10})

    # =========================================================================
    # DATA TABLES (Dimensions + Facts)
    # =========================================================================
    print("Writing Dimension & Fact sheets (46,534 sales rows)...")
    write_df_sheet(wb, "Dim_Outlets", dim_outlets, "tbl_Dim_Outlets", date_cols={"Onboarded_Date"})
    write_df_sheet(wb, "Dim_SKUs", dim_skus, "tbl_Dim_SKUs")
    write_df_sheet(wb, "Dim_Promotions", dim_promos, "tbl_Dim_Promotions", date_cols={"Start_Date", "End_Date"})
    write_df_sheet(wb, "Fact_Targets", fact_targets, "tbl_Fact_Targets", date_cols={"Date"})
    write_df_sheet(wb, "Fact_Sales", fact_sales_xl, "tbl_Fact_Sales", date_cols={"Invoice_Date"})

    # Remove initial empty sheet
    wb.remove(default_ws)

    wb.save(OUT_PATH)
    print(f"Workbook saved successfully: {OUT_PATH} ({OUT_PATH.stat().st_size / 1024 / 1024:.2f} MB)")


if __name__ == "__main__":
    main()
