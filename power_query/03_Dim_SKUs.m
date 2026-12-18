// ============================================================================
// 03_Dim_SKUs.m
// Cleans master_skus.csv, preserves packaging acronyms (PET, RGB, ml), sets types
// ============================================================================
let
    Source = Csv.Document(
        File.Contents(pFolderPath & "master_skus.csv"),
        [Delimiter=",", Columns=11, Encoding=65001, QuoteStyle=QuoteStyle.None]
    ),
    PromotedHeaders = Table.PromoteHeaders(Source, [PromoteAllScalars=true]),

    CleanTextCols = Table.TransformColumns(
        PromotedHeaders,
        {
            {"SKU_ID", fxCleanText, type text},
            {"SKU_Name", fxCleanText, type text},
            {"Brand", fxCleanText, type text},
            {"Pack_Group", fxCleanText, type text},
            {"Consumption_Occasion", fxCleanText, type text}
        }
    ),

    NormalizeCategory = Table.TransformColumns(
        CleanTextCols,
        {
            {"Category", each let k = Text.Lower(fxCleanText(_)) in
                if k = "rtd tea" then "RTD Tea"
                else if k = "sparkling zero" then "Sparkling Zero"
                else Text.Proper(k), type text}
        }
    ),

    PackMap = [
        #"can 330ml" = "Can 330ml",
        #"pet 250ml" = "PET 250ml",
        #"rgb 250ml" = "RGB 250ml",
        #"pet 1l" = "PET 1L",
        #"pet 2l" = "PET 2L",
        #"pet 330ml" = "PET 330ml",
        #"pet 1.5l" = "PET 1.5L",
        #"pet 600ml" = "PET 600ml",
        #"rgb 330ml" = "RGB 330ml",
        #"tetra 250ml" = "Tetra 250ml",
        #"tetra 1l" = "Tetra 1L",
        #"pet 300ml" = "PET 300ml",
        #"can 250ml" = "Can 250ml",
        #"pet 500ml" = "PET 500ml"
    ],
    NormalizePackType = Table.TransformColumns(
        NormalizeCategory,
        {{"Pack_Type", each Record.FieldOrDefault(PackMap, Text.Lower(fxCleanText(_)), fxCleanText(_)), type text}}
    ),

    StandardizeActive = Table.TransformColumns(
        NormalizePackType,
        {{"Is_Active", each let v = fxCleanText(_) in List.Contains({"yes", "y", "true", "1"}, Text.Lower(if v = null then "" else v)), type logical}}
    ),

    TypedCols = Table.TransformColumnTypes(
        StandardizeActive,
        {
            {"UC_Factor", type number},
            {"List_Price_EGP", Currency.Type},
            {"Unit_COGS_EGP", Currency.Type}
        }
    ),
    SortedRows = Table.Sort(TypedCols, {{"SKU_ID", Order.Ascending}})
in
    SortedRows
