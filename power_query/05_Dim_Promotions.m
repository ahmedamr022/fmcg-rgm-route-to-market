// ============================================================================
// 05_Dim_Promotions.m
// Cleans promo_calendar.csv, parses mixed dates, calculates campaign duration
// ============================================================================
let
    Source = Csv.Document(
        File.Contents(pFolderPath & "promo_calendar.csv"),
        [Delimiter=",", Columns=9, Encoding=65001, QuoteStyle=QuoteStyle.None]
    ),
    PromotedHeaders = Table.PromoteHeaders(Source, [PromoteAllScalars=true]),

    CleanCols = Table.TransformColumns(
        PromotedHeaders,
        {
            {"Promo_ID", fxCleanText, type text},
            {"Promo_Name", fxCleanText, type text},
            {"Mechanic", fxCleanText, type text},
            {"Target_Segment", fxCleanText, type text},
            {"Target_Channel", fxNormalizeChannel, type text},
            {"Start_Date", fxParseMixedDate, type date},
            {"End_Date", fxParseMixedDate, type date}
        }
    ),

    TypedNums = Table.TransformColumnTypes(
        CleanCols,
        {
            {"Promo_Discount_Pct", Percentage.Type},
            {"Promo_Spend_EGP", Currency.Type}
        }
    ),

    AddDuration = Table.AddColumn(
        TypedNums,
        "Duration_Days",
        each Duration.Days([End_Date] - [Start_Date]) + 1,
        Int64.Type
    ),
    SortedRows = Table.Sort(AddDuration, {{"Promo_ID", Order.Ascending}})
in
    SortedRows
