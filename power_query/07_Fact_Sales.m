// ============================================================================
// 07_Fact_Sales.m
// Full DMS ETL: cleans dates/text, filters test/zero lines, deduplicates sync retries,
// converts Physical Cases -> Unit Cases via Dim_SKUs, computes GSV, NSR & GM.
// ============================================================================
let
    Source = Csv.Document(
        File.Contents(pFolderPath & "dms_invoices_2025_2026.csv"),
        [Delimiter=",", Columns=13, Encoding=65001, QuoteStyle=QuoteStyle.None]
    ),
    PromotedHeaders = Table.PromoteHeaders(Source, [PromoteAllScalars=true]),

    CleanCols = Table.TransformColumns(
        PromotedHeaders,
        {
            {"Invoice_ID", fxCleanText, type text},
            {"Outlet_ID", fxCleanText, type text},
            {"SKU_ID", fxCleanText, type text},
            {"Sales_Rep_ID", fxCleanText, type text},
            {"Line_Type", fxCleanText, type text},
            {"Channel", fxNormalizeChannel, type text},
            {"Region", fxNormalizeRegion, type text},
            {"Invoice_Date", fxParseMixedDate, type date},
            {"Promo_ID", each let p = fxCleanText(_) in if p = null or List.Contains({"", "N/A", "NULL", "-"}, Text.Upper(p)) then null else p, type text}
        }
    ),

    TypedMetrics = Table.TransformColumnTypes(
        CleanCols,
        {
            {"Physical_Cases", Int64.Type},
            {"List_Price_EGP", Currency.Type},
            {"Discount_Pct", Percentage.Type},
            {"Unit_COGS_EGP", Currency.Type}
        }
    ),

    // Remove test outlets & zero-quantity lines
    FilterValid = Table.SelectRows(
        TypedMetrics,
        each not Text.StartsWith([Outlet_ID], "TEST-") and [Physical_Cases] <> 0
    ),

    // Deduplicate exact DMS sync retries
    Deduplicated = Table.Distinct(FilterValid, {"Invoice_ID", "SKU_ID", "Line_Type"}),

    // Merge UC_Factor from Dim_SKUs
    MergedSKUs = Table.NestedJoin(Deduplicated, {"SKU_ID"}, Dim_SKUs, {"SKU_ID"}, "SKU_Info", JoinKind.LeftOuter),
    ExpandedUC = Table.ExpandTableColumn(MergedSKUs, "SKU_Info", {"UC_Factor"}, {"UC_Factor"}),

    // Compute RGM & P&L Line Metrics
    AddUnitCases = Table.AddColumn(ExpandedUC, "Unit_Cases", each Number.Round([Physical_Cases] * [UC_Factor], 3), type number),
    AddGSV       = Table.AddColumn(AddUnitCases, "GSV_EGP", each Number.Round([Physical_Cases] * [List_Price_EGP], 2), Currency.Type),
    AddDisc      = Table.AddColumn(AddGSV, "Discount_EGP", each Number.Round([GSV_EGP] * [Discount_Pct], 2), Currency.Type),
    AddNSR       = Table.AddColumn(AddDisc, "NSR_EGP", each Number.Round([GSV_EGP] - [Discount_EGP], 2), Currency.Type),
    AddCOGS      = Table.AddColumn(AddNSR, "COGS_EGP", each Number.Round([Physical_Cases] * [Unit_COGS_EGP], 2), Currency.Type),
    AddGM        = Table.AddColumn(AddCOGS, "Gross_Margin_EGP", each Number.Round([NSR_EGP] - [COGS_EGP], 2), Currency.Type),

    RemovedHelper = Table.RemoveColumns(AddGM, {"UC_Factor"}),
    SortedRows    = Table.Sort(RemovedHelper, {{"Invoice_Date", Order.Ascending}, {"Invoice_ID", Order.Ascending}, {"SKU_ID", Order.Ascending}})
in
    SortedRows
