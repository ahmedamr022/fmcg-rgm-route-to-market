// ============================================================================
// 04_Dim_Outlets.m
// Cleans master_outlets.csv, removes test outlets & historical rep duplicates
// ============================================================================
let
    Source = Csv.Document(
        File.Contents(pFolderPath & "master_outlets.csv"),
        [Delimiter=",", Columns=9, Encoding=65001, QuoteStyle=QuoteStyle.None]
    ),
    PromotedHeaders = Table.PromoteHeaders(Source, [PromoteAllScalars=true]),

    CleanCols = Table.TransformColumns(
        PromotedHeaders,
        {
            {"Outlet_ID", fxCleanText, type text},
            {"Outlet_Name", fxCleanText, type text},
            {"City", fxCleanText, type text},
            {"Assigned_Tier", fxCleanText, type text},
            {"Sales_Rep_ID", fxCleanText, type text},
            {"Channel", fxNormalizeChannel, type text},
            {"Region", fxNormalizeRegion, type text},
            {"Onboarded_Date", fxParseMixedDate, type date}
        }
    ),

    FilterOutTest = Table.SelectRows(CleanCols, each not Text.StartsWith([Outlet_ID], "TEST-")),

    StandardizeCooler = Table.TransformColumns(
        FilterOutTest,
        {{"Has_Company_Cooler", each let v = fxCleanText(_) in List.Contains({"yes", "y", "true", "1"}, Text.Lower(if v = null then "" else v)), type logical}}
    ),

    // Keep current rep over historical REP-OLD when deduplicating Outlet_ID
    AddRepPriority = Table.AddColumn(StandardizeCooler, "_RepPriority", each if [Sales_Rep_ID] = "REP-OLD" then 1 else 0, Int64.Type),
    SortedForDedup = Table.Sort(AddRepPriority, {{"Outlet_ID", Order.Ascending}, {"_RepPriority", Order.Ascending}}),
    Deduplicated   = Table.Distinct(SortedForDedup, {"Outlet_ID"}),
    RemovedHelper  = Table.RemoveColumns(Deduplicated, {"_RepPriority"})
in
    RemovedHelper
