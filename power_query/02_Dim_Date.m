// ============================================================================
// 02_Dim_Date.m
// Dynamic Calendar Table (2025-01-01 to 2026-12-31) with FMCG Seasonality Flags
// ============================================================================
let
    StartDate = #date(2025, 1, 1),
    EndDate   = #date(2026, 12, 31),
    DayCount  = Duration.Days(EndDate - StartDate) + 1,
    DateList  = List.Dates(StartDate, DayCount, #duration(1, 0, 0, 0)),
    ToTable   = Table.FromList(DateList, Splitter.SplitByNothing(), {"Date"}, null, ExtraValues.Error),
    TypedDate = Table.TransformColumnTypes(ToTable, {{"Date", type date}}),

    AddDateKey      = Table.AddColumn(TypedDate, "Date_Key", each Int64.From(Date.ToText([Date], "yyyyMMdd")), Int64.Type),
    AddYear         = Table.AddColumn(AddDateKey, "Year", each Date.Year([Date]), Int64.Type),
    AddQuarterNum   = Table.AddColumn(AddYear, "Quarter_Num", each Date.QuarterOfYear([Date]), Int64.Type),
    AddQuarter      = Table.AddColumn(AddQuarterNum, "Quarter", each "Q" & Text.From([Quarter_Num]), type text),
    AddYearQuarter  = Table.AddColumn(AddQuarter, "Year_Quarter", each Text.From([Year]) & "-Q" & Text.From([Quarter_Num]), type text),
    AddMonthNum     = Table.AddColumn(AddYearQuarter, "Month_Num", each Date.Month([Date]), Int64.Type),
    AddMonthName    = Table.AddColumn(AddMonthNum, "Month_Name", each Date.MonthName([Date], "en-US"), type text),
    AddMonthShort   = Table.AddColumn(AddMonthName, "Month_Short", each Text.Start([Month_Name], 3), type text),
    AddYearMonth    = Table.AddColumn(AddMonthShort, "Year_Month", each Date.ToText([Date], "yyyy-MM"), type text),
    AddMonthStart   = Table.AddColumn(AddYearMonth, "Month_Start_Date", each Date.StartOfMonth([Date]), type date),
    AddDayName      = Table.AddColumn(AddMonthStart, "Day_Name", each Date.DayOfWeekName([Date], "en-US"), type text),
    AddWeekendEG    = Table.AddColumn(AddDayName, "Is_Weekend_EG", each Date.DayOfWeek([Date], Day.Monday) >= 4 and Date.DayOfWeek([Date], Day.Monday) <= 5, type logical),

    AddRamadanFlag  = Table.AddColumn(
        AddWeekendEG,
        "Is_Ramadan",
        each ([Date] >= #date(2025, 2, 28) and [Date] <= #date(2025, 3, 30))
          or ([Date] >= #date(2026, 2, 17) and [Date] <= #date(2026, 3, 19)),
        type logical
    ),
    AddSeason = Table.AddColumn(
        AddRamadanFlag,
        "Season",
        each if [Is_Ramadan] then "Ramadan Peak"
             else if List.Contains({5, 6, 7, 8, 9}, [Month_Num]) then "Summer Peak"
             else "Standard / Winter",
        type text
    )
in
    AddSeason
