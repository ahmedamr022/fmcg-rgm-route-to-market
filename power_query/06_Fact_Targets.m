// ============================================================================
// 06_Fact_Targets.m
// Unpivots wide monthly sales targets (Jan..Dec) into star-schema Fact grain
// ============================================================================
let
    Source = Csv.Document(
        File.Contents(pFolderPath & "sales_targets_monthly.csv"),
        [Delimiter=",", Columns=15, Encoding=65001, QuoteStyle=QuoteStyle.None]
    ),
    PromotedHeaders = Table.PromoteHeaders(Source, [PromoteAllScalars=true]),

    TypedBase = Table.TransformColumnTypes(PromotedHeaders, {{"Year", Int64.Type}}),
    CleanTextCols = Table.TransformColumns(
        TypedBase,
        {
            {"Region", fxNormalizeRegion, type text},
            {"Channel", fxNormalizeChannel, type text}
        }
    ),

    UnpivotedMonths = Table.UnpivotOtherColumns(
        CleanTextCols,
        {"Year", "Region", "Channel"},
        "Month_Short",
        "Target_NSR_EGP"
    ),

    MonthMap = [
        Jan = 1, Feb = 2, Mar = 3, Apr = 4, May = 5, Jun = 6,
        Jul = 7, Aug = 8, Sep = 9, Oct = 10, Nov = 11, Dec = 12
    ],
    AddMonthNum = Table.AddColumn(
        UnpivotedMonths,
        "Month_Num",
        each Record.Field(MonthMap, [Month_Short]),
        Int64.Type
    ),
    AddDate = Table.AddColumn(
        AddMonthNum,
        "Date",
        each #date([Year], [Month_Num], 1),
        type date
    ),

    TypedTarget = Table.TransformColumnTypes(AddDate, {{"Target_NSR_EGP", Currency.Type}}),
    FilterNonZero = Table.SelectRows(TypedTarget, each [Target_NSR_EGP] > 0),
    SelectFinalCols = Table.SelectColumns(FilterNonZero, {"Date", "Year", "Month_Num", "Region", "Channel", "Target_NSR_EGP"}),
    SortedRows = Table.Sort(SelectFinalCols, {{"Date", Order.Ascending}, {"Region", Order.Ascending}, {"Channel", Order.Ascending}})
in
    SortedRows
