// ============================================================================
// 01_Parameters_and_Helpers.m
// Create these as separate blank queries in Power Query (Excel & Power BI)
// ============================================================================

// --- Query 1: pFolderPath (Parameter) ---
"D:\Projects\fmcg-rgm-route-to-market\data\raw\" meta [IsParameterQuery=true, Type="Text", IsParameterQueryRequired=true]

// --- Query 2: fxCleanText (Custom Function) ---
// Trims leading/trailing spaces and collapses double spaces
(inputText as nullable text) as nullable text =>
let
    Cleaned = if inputText = null then null
              else Text.Combine(List.Select(Text.Split(Text.Trim(Text.Clean(inputText)), " "), each _ <> ""), " ")
in
    Cleaned

// --- Query 3: fxNormalizeChannel (Custom Function) ---
(rawChannel as nullable text) as nullable text =>
let
    CleanVal = fxCleanText(rawChannel),
    Key = Text.Lower(if CleanVal = null then "" else CleanVal),
    ChannelMap = [
        #"modern trade" = "Modern Trade",
        #"traditional trade" = "Traditional Trade",
        #"horeca" = "HoReCa",
        #"wholesale" = "Wholesale"
    ],
    Result = Record.FieldOrDefault(ChannelMap, Key, Text.Proper(Key))
in
    Result

// --- Query 4: fxNormalizeRegion (Custom Function) ---
(rawRegion as nullable text) as nullable text =>
let
    CleanVal = fxCleanText(rawRegion),
    Key = Text.Lower(if CleanVal = null then "" else CleanVal),
    RegionMap = [
        #"greater cairo" = "Greater Cairo",
        #"alexandria" = "Alexandria",
        #"delta" = "Delta",
        #"canal" = "Canal",
        #"upper egypt" = "Upper Egypt"
    ],
    Result = Record.FieldOrDefault(RegionMap, Key, Text.Proper(Key))
in
    Result

// --- Query 5: fxParseMixedDate (Custom Function) ---
// Handles ISO (2025-03-14), Slash (2025/03/14), and Month-Text (14-Mar-2025)
(rawDate as nullable text) as nullable date =>
let
    Trimmed = fxCleanText(rawDate),
    Parsed = if Trimmed = null or Trimmed = "" then null
             else try Date.FromText(Trimmed, [Format="yyyy-MM-dd", Culture="en-US"])
                  otherwise try Date.FromText(Trimmed, [Format="dd-MMM-yyyy", Culture="en-US"])
                  otherwise try Date.FromText(Trimmed, [Format="yyyy/MM/dd", Culture="en-US"])
                  otherwise Date.FromText(Trimmed, "en-US")
in
    Parsed
