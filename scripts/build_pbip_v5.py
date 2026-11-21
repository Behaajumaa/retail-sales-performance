"""Generate a Power BI Project (PBIP) for Project 01 - Retail Sales Performance.
Output: <out>/Retail Sales Performance.pbip + .SemanticModel + .Report folders."""
import json, os, shutil, sys, uuid
from pathlib import Path

OUT = Path(sys.argv[1]); BG = Path(sys.argv[2])
CSV = r"D:\Desktop\Data Analysis Projects\01_Retail_Sales_Performance\data\clean\fact_sales.csv"
NAME = "Retail Sales Performance"
SM, RP = OUT / f"{NAME}.SemanticModel", OUT / f"{NAME}.Report"
if OUT.exists(): shutil.rmtree(OUT)
SCH = "https://developer.microsoft.com/json-schemas/fabric"

def w(p, content):
    p.parent.mkdir(parents=True, exist_ok=True)
    if not isinstance(content, str): content = json.dumps(content, indent=2, ensure_ascii=False)
    p.write_text(content, encoding="utf-8")

# ------------------------------------------------------------------ project file
w(OUT / f"{NAME}.pbip", {"$schema": f"{SCH}/pbip/pbipProperties/1.0.0/schema.json", "version": "1.0",
    "artifacts": [{"report": {"path": f"{NAME}.Report"}}], "settings": {"enableAutoRecovery": True}})

# ------------------------------------------------------------------ semantic model (TMDL)
w(SM / "definition.pbism", {"$schema": f"{SCH}/item/semanticModel/definitionProperties/1.0.0/schema.json",
                             "version": "4.2", "settings": {}})
w(SM / "definition/database.tmdl", "database\n\tcompatibilityLevel: 1567\n")
w(SM / "definition/model.tmdl", """model Model
\tculture: en-US
\tdefaultPowerBIDataSourceVersion: powerBI_V3
\tdiscourageImplicitMeasures
\tsourceQueryCulture: en-US

ref table Sales
ref table Date
ref table 'Channel Filter'
ref table 'Year Filter'
""")

# name, source column, dataType, M type, extra
cols = [
    ("Transaction ID", "transaction_id", "string", "type text", "summarizeBy: none"),
    ("Transaction Date", "transaction_date", "dateTime", "type date", "formatString: dd mmm yyyy\n\t\tsummarizeBy: none"),
    ("Customer ID", "customer_id", "string", "type text", "summarizeBy: none"),
    ("Department", "department", "string", "type text", "summarizeBy: none"),
    ("Category", "category", "string", "type text", "summarizeBy: none"),
    ("Item", "item", "string", "type text", "summarizeBy: none"),
    ("Item Code", "item_code", "string", "type text", "summarizeBy: none"),
    ("Price Per Unit", "price_per_unit", "double", "type number", "formatString: \\$#,0.00\n\t\tsummarizeBy: none"),
    ("Price Band", "price_band", "string", "type text", "summarizeBy: none"),
    ("Quantity", "quantity", "int64", "Int64.Type", "formatString: 0\n\t\tsummarizeBy: sum"),
    ("Basket Size", "basket_size", "string", "type text", "summarizeBy: none"),
    ("Total Spent", "total_spent", "double", "type number", "formatString: \\$#,0.00\n\t\tsummarizeBy: sum"),
    ("Payment Method", "payment_method", "string", "type text", "summarizeBy: none"),
    ("Channel", "location", "string", "type text", "summarizeBy: none"),
    ("Discount Applied", "discount_applied", "string", "type text", "summarizeBy: none"),
    ("Is Complete Month", "is_complete_month", "boolean", "type logical", "summarizeBy: none"),
]
keep = [c[1] for c in cols]
types = ", ".join(f'{{"{c[1]}", {c[3]}}}' for c in cols)
measures = [
    ("Total Revenue", "SUM(Sales[Total Spent])", "\\$#,0", "Core"),
    ("Transactions", "COUNTROWS(Sales)", "#,0", "Core"),
    ("Avg Order Value", "DIVIDE([Total Revenue], [Transactions])", "\\$#,0.00", "Core"),
    ("Units Sold", "SUM(Sales[Quantity])", "#,0", "Core"),
    ("Avg Units per Order", "DIVIDE([Units Sold], [Transactions])", "0.0", "Core"),
    ("Customers", "DISTINCTCOUNT(Sales[Customer ID])", "#,0", "Core"),
    ("Revenue (Complete Months)", "CALCULATE([Total Revenue], KEEPFILTERS(Sales[Is Complete Month] = TRUE()))", "#,0", "Trend"),
    ("KPI Revenue", "FORMAT([Total Revenue] / 1000000, \"$0.00\") & \"M\"", "", "KPI"),
    ("Revenue PY", "CALCULATE([Total Revenue], SAMEPERIODLASTYEAR('Date'[Date]), REMOVEFILTERS('Year Filter'))", "\\$#,0", "Trend"),
    ("Revenue YoY %", "VAR cur = [Total Revenue] VAR py = [Revenue PY] RETURN IF(NOT ISBLANK(py), DIVIDE(cur - py, py))", "+0.0%;-0.0%;0.0%", "Trend"),
    ("Revenue Share %", "DIVIDE([Total Revenue], CALCULATE([Total Revenue], ALLSELECTED(Sales)))", "0.0%", "Mix"),
    ("Discounted Revenue %", "DIVIDE(CALCULATE([Total Revenue], Sales[Discount Applied] = \"Yes\"), [Total Revenue])", "0.0%", "Mix"),
    ("Last Full Year", "VAR vLastDate = CALCULATE(MAX(Sales[Transaction Date]), REMOVEFILTERS()) VAR lastFull = YEAR(vLastDate) - IF(MONTH(vLastDate) = 12 && DAY(vLastDate) = 31, 0, 1) RETURN MIN(MAX('Date'[Year]), lastFull)", "0", "KPI"),
    ("Delta Revenue", "VAR yr = [Last Full Year] VAR cur = CALCULATE([Total Revenue], REMOVEFILTERS('Date'), REMOVEFILTERS('Year Filter'), 'Date'[Year] = yr) VAR py = CALCULATE([Total Revenue], REMOVEFILTERS('Date'), REMOVEFILTERS('Year Filter'), 'Date'[Year] = yr - 1) RETURN IF(ISBLANK(cur) || ISBLANK(py), yr & \" · first year\", FORMAT(DIVIDE(cur - py, py), \"▲ 0.0%;▼ 0.0%\") & \" vs \" & (yr - 1))", "", "KPI"),
    ("Delta Transactions", "VAR yr = [Last Full Year] VAR cur = CALCULATE([Transactions], REMOVEFILTERS('Date'), REMOVEFILTERS('Year Filter'), 'Date'[Year] = yr) VAR py = CALCULATE([Transactions], REMOVEFILTERS('Date'), REMOVEFILTERS('Year Filter'), 'Date'[Year] = yr - 1) RETURN IF(ISBLANK(cur) || ISBLANK(py), yr & \" · first year\", FORMAT(DIVIDE(cur - py, py), \"▲ 0.0%;▼ 0.0%\") & \" vs \" & (yr - 1))", "", "KPI"),
    ("Delta AOV", "VAR yr = [Last Full Year] VAR cur = CALCULATE([Avg Order Value], REMOVEFILTERS('Date'), REMOVEFILTERS('Year Filter'), 'Date'[Year] = yr) VAR py = CALCULATE([Avg Order Value], REMOVEFILTERS('Date'), REMOVEFILTERS('Year Filter'), 'Date'[Year] = yr - 1) RETURN IF(ISBLANK(cur) || ISBLANK(py), yr & \" · first year\", FORMAT(DIVIDE(cur - py, py), \"▲ 0.0%;▼ 0.0%\") & \" vs \" & (yr - 1))", "", "KPI"),
    ("Delta Units", "VAR yr = [Last Full Year] VAR cur = CALCULATE([Units Sold], REMOVEFILTERS('Date'), REMOVEFILTERS('Year Filter'), 'Date'[Year] = yr) VAR py = CALCULATE([Units Sold], REMOVEFILTERS('Date'), REMOVEFILTERS('Year Filter'), 'Date'[Year] = yr - 1) RETURN IF(ISBLANK(cur) || ISBLANK(py), yr & \" · first year\", FORMAT(DIVIDE(cur - py, py), \"▲ 0.0%;▼ 0.0%\") & \" vs \" & (yr - 1))", "", "KPI"),
    ("Title Trend", "VAR yr = [Last Full Year] VAR cur = CALCULATE([Total Revenue], REMOVEFILTERS('Date'), REMOVEFILTERS('Year Filter'), 'Date'[Year] = yr) VAR py = CALCULATE([Total Revenue], REMOVEFILTERS('Date'), REMOVEFILTERS('Year Filter'), 'Date'[Year] = yr - 1) RETURN \"Monthly revenue · \" & IF(ISBLANK(py), yr & \" total \" & FORMAT(cur / 1000, \"$#,0\") & \"K\", yr & \" closed \" & FORMAT(DIVIDE(cur - py, py), \"+0.0%;-0.0%\") & \" vs \" & (yr - 1))", "", "Titles"),
    ("Title Category", "VAR t = TOPN(1, VALUES(Sales[Category]), [Total Revenue]) VAR topName = MAXX(t, Sales[Category]) VAR topRev = MAXX(t, [Total Revenue]) VAR lowRev = MINX(VALUES(Sales[Category]), [Total Revenue]) RETURN topName & \" leads at \" & FORMAT(topRev / 1000, \"$#,0\") & \"K · gap to lowest \" & FORMAT(DIVIDE(topRev - lowRev, lowRev), \"0%\")", "", "Titles"),
    ("Title Basket", "VAR r = CALCULATE([Total Revenue], Sales[Basket Size] = \"Large (8-10)\") VAR n = CALCULATE([Transactions], Sales[Basket Size] = \"Large (8-10)\") VAR rt = CALCULATE([Total Revenue], REMOVEFILTERS(Sales[Basket Size])) VAR nt = CALCULATE([Transactions], REMOVEFILTERS(Sales[Basket Size])) RETURN \"Large baskets: \" & FORMAT(DIVIDE(n, nt), \"0%\") & \" of orders → \" & FORMAT(DIVIDE(r, rt), \"0%\") & \" of revenue\"", "", "Titles"),
    ("Title Price", "VAR r = CALCULATE([Total Revenue], Sales[Price Band] = \"Premium (30+)\") VAR n = CALCULATE([Transactions], Sales[Price Band] = \"Premium (30+)\") VAR rt = CALCULATE([Total Revenue], REMOVEFILTERS(Sales[Price Band])) VAR nt = CALCULATE([Transactions], REMOVEFILTERS(Sales[Price Band])) RETURN \"Premium items: \" & FORMAT(DIVIDE(n, nt), \"0%\") & \" of orders → \" & FORMAT(DIVIDE(r, rt), \"0%\") & \" of revenue\"", "", "Titles"),
    ("Title Channel", "VAR o = DIVIDE(CALCULATE([Total Revenue], Sales[Channel] = \"Online\"), CALCULATE([Total Revenue], REMOVEFILTERS(Sales[Channel]), REMOVEFILTERS('Channel Filter'))) RETURN IF(o >= 0.5, \"Online leads: \", \"In-store leads: \") & FORMAT(MAX(o, 1 - o), \"0%\") & \" of revenue\"", "", "Titles"),
]
t = ["table Sales", ""]
for name, expr, fmt, folder in measures:
    t += [f"\tmeasure '{name}' = {expr}"] + ([f"\t\tformatString: {fmt}"] if fmt else []) + [f"\t\tdisplayFolder: {folder}", ""]
for name, src, dt, _, extra in cols:
    t += [f"\tcolumn '{name}'", f"\t\tdataType: {dt}", f"\t\t{extra}", f"\t\tsourceColumn: {src}", ""]
m = f'''let
    Source = Csv.Document(File.Contents("{CSV}"), [Delimiter=",", Encoding=65001, QuoteStyle=QuoteStyle.Csv]),
    Promoted = Table.PromoteHeaders(Source, [PromoteAllScalars=true]),
    Selected = Table.SelectColumns(Promoted, {{{", ".join('"%s"' % k for k in keep)}}}),
    Typed = Table.TransformColumnTypes(Selected, {{{types}}}, "en-US")
in
    Typed'''
t += ["\tpartition Sales = m", "\t\tmode: import", "\t\tsource ="] + ["\t\t\t\t" + l for l in m.split("\n")] + [""]
w(SM / "definition/tables/Sales.tmdl", "\n".join(t))

dm = '''let
    Start = #date(2022, 1, 1),
    Days = Duration.Days(#date(2025, 1, 31) - Start) + 1,
    Dates = List.Dates(Start, Days, #duration(1, 0, 0, 0)),
    T = Table.FromList(Dates, Splitter.SplitByNothing(), {"Date"}),
    Typed = Table.TransformColumnTypes(T, {{"Date", type date}}),
    Year = Table.AddColumn(Typed, "Year", each Date.Year([Date]), Int64.Type),
    MonthStart = Table.AddColumn(Year, "Month Start", each Date.StartOfMonth([Date]), type date),
    Month = Table.AddColumn(MonthStart, "Month", each Date.ToText([Date], "MMM yyyy", "en-US"), type text),
    MonthKey = Table.AddColumn(Month, "Month Key", each Date.Year([Date]) * 100 + Date.Month([Date]), Int64.Type),
    Weekday = Table.AddColumn(MonthKey, "Weekday", each Date.DayOfWeekName([Date], "en-US"), type text),
    WeekdayNo = Table.AddColumn(Weekday, "Weekday No", each Date.DayOfWeek([Date], Day.Monday) + 1, Int64.Type)
in
    WeekdayNo'''
d = ["table Date", "\tdataCategory: Time", "",
     "\tcolumn Date", "\t\tdataType: dateTime", "\t\tisKey", "\t\tformatString: dd mmm yyyy", "\t\tsummarizeBy: none", "\t\tsourceColumn: Date", "",
     "\tcolumn Year", "\t\tdataType: int64", "\t\tformatString: 0", "\t\tsummarizeBy: none", "\t\tsourceColumn: Year", "",
     "\tcolumn 'Month Start'", "\t\tdataType: dateTime", "\t\tformatString: mmm yyyy", "\t\tsummarizeBy: none", "\t\tsourceColumn: Month Start", "",
     "\tcolumn Month", "\t\tdataType: string", "\t\tsummarizeBy: none", "\t\tsortByColumn: 'Month Key'", "\t\tsourceColumn: Month", "",
     "\tcolumn 'Month Key'", "\t\tdataType: int64", "\t\tisHidden", "\t\tformatString: 0", "\t\tsummarizeBy: none", "\t\tsourceColumn: Month Key", "",
     "\tcolumn Weekday", "\t\tdataType: string", "\t\tsummarizeBy: none", "\t\tsortByColumn: 'Weekday No'", "\t\tsourceColumn: Weekday", "",
     "\tcolumn 'Weekday No'", "\t\tdataType: int64", "\t\tisHidden", "\t\tformatString: 0", "\t\tsummarizeBy: none", "\t\tsourceColumn: Weekday No", "",
     "\tpartition Date = m", "\t\tmode: import", "\t\tsource ="] + ["\t\t\t\t" + l for l in dm.split("\n")] + [""]
w(SM / "definition/tables/Date.tmdl", "\n".join(d))
# "All" pill tables: a bridge row maps "All" to every value, so selecting All shows everything (like the Figma pills)
def pill_table(name, key, ktype, values):
    rows = [("All", v, 0) for v in values] + [(str(v), v, i + 1) for i, v in enumerate(values)]
    lit = lambda v: f'"{v}"' if isinstance(v, str) else str(v)
    dax = (f'DATATABLE("Option", STRING, "{key}", {"STRING" if ktype == "string" else "INTEGER"}, "Sort", INTEGER, {{'
           + ", ".join("{" + f'"{o}", {lit(k)}, {n}' + "}" for o, k, n in rows) + "})")
    return "\n".join([f"table '{name}'", "",
        "\tcolumn Option", "\t\tdataType: string", "\t\tsummarizeBy: none", "\t\tsortByColumn: Sort", "\t\tsourceColumn: [Option]", "",
        f"\tcolumn {key}", f"\t\tdataType: {ktype}", "\t\tisHidden", "\t\tsummarizeBy: none", f"\t\tsourceColumn: [{key}]", "",
        "\tcolumn Sort", "\t\tdataType: int64", "\t\tisHidden", "\t\tsummarizeBy: none", "\t\tsourceColumn: [Sort]", "",
        f"\tpartition '{name}' = calculated", "\t\tmode: import", f"\t\tsource = {dax}", ""])
w(SM / "definition/tables/Channel Filter.tmdl", pill_table("Channel Filter", "Channel", "string", ["Online", "In-store"]))
w(SM / "definition/tables/Year Filter.tmdl", pill_table("Year Filter", "Year", "int64", [2022, 2023, 2024, 2025]))
w(SM / "definition/relationships.tmdl",
  "relationship Sales_Date\n\tfromColumn: Sales.'Transaction Date'\n\ttoColumn: Date.Date\n\n"
  "relationship Sales_ChannelFilter\n\tfromCardinality: many\n\ttoCardinality: many\n\tfromColumn: Sales.Channel\n\ttoColumn: 'Channel Filter'.Channel\n\n"
  "relationship Date_YearFilter\n\tfromCardinality: many\n\ttoCardinality: many\n\tfromColumn: Date.Year\n\ttoColumn: 'Year Filter'.Year\n")

# ------------------------------------------------------------------ report (PBIR)
D = RP / "definition"
w(RP / "definition.pbir", {"$schema": f"{SCH}/item/report/definitionProperties/1.0.0/schema.json",
                           "version": "4.0", "datasetReference": {"byPath": {"path": f"../{NAME}.SemanticModel"}}})
theme = {
    "name": "Navy Teal v4",
    "dataColors": ["#071B2B", "#167D8D", "#B9E4E8", "#5E6B76", "#0D4F5C", "#7FC4CC", "#E4E8EA", "#2E4A5F"],
    "foreground": "#0F1E2B", "foregroundNeutralSecondary": "#5E6B76", "background": "#FFFFFF",
    "backgroundLight": "#EEEEEE", "tableAccent": "#071B2B", "good": "#167D8D", "bad": "#B5543C", "neutral": "#B9E4E8",
    "textClasses": {"callout": {"fontSize": 20, "fontFace": "Segoe UI Semibold", "color": "#FFFFFF"},
                    "title": {"fontSize": 11, "fontFace": "Segoe UI Semibold", "color": "#0F1E2B"},
                    "label": {"fontSize": 9, "fontFace": "Segoe UI", "color": "#5E6B76"}},
    "visualStyles": {"*": {"*": {"background": [{"show": False}], "border": [{"show": False}],
                                 "dropShadow": [{"show": False}], "visualHeader": [{"show": False}],
                                 "title": [{"show": False}]}}},
}
bg_name = "retail_background_v4.png"; theme_name = "NavyTealV4.json"
w(RP / f"StaticResources/RegisteredResources/{theme_name}", theme)
(RP / "StaticResources/RegisteredResources").mkdir(parents=True, exist_ok=True)
shutil.copy(BG, RP / f"StaticResources/RegisteredResources/{bg_name}")
w(D / "version.json", {"$schema": f"{SCH}/item/report/definition/versionMetadata/1.0.0/schema.json", "version": "2.0.0"})
w(D / "report.json", {
    "$schema": f"{SCH}/item/report/definition/report/1.2.0/schema.json",
    "themeCollection": {"customTheme": {"name": theme_name, "reportVersionAtImport": "5.61", "type": "RegisteredResources"}},
    "resourcePackages": [{"name": "RegisteredResources", "type": "RegisteredResources", "items": [
        {"name": theme_name, "path": theme_name, "type": "CustomTheme"},
        {"name": bg_name, "path": bg_name, "type": "Image"}]}],
    "layoutOptimization": "None",
    "settings": {"useStylableVisualContainerHeader": True, "exportDataMode": "AllowSummarized"}})
PAGE = "overview"
w(D / "pages/pages.json", {"$schema": f"{SCH}/item/report/definition/pagesMetadata/1.0.0/schema.json",
                           "pageOrder": [PAGE], "activePageName": PAGE})
L = lambda v: {"expr": {"Literal": {"Value": v}}}
w(D / f"pages/{PAGE}/page.json", {
    "$schema": f"{SCH}/item/report/definition/page/1.3.0/schema.json",
    "name": PAGE, "displayName": "Overview", "displayOption": "FitToPage", "height": 720, "width": 1280,
    "objects": {
        "background": [{"properties": {"image": {"image": {"name": L(f"'{bg_name}'"),
            "url": {"expr": {"ResourcePackageItem": {"PackageName": "RegisteredResources", "PackageType": 1, "ItemName": bg_name}}},
            "scaling": L("'Fit'")}}, "transparency": L("0D")}}],
        "outspace": [{"properties": {"color": {"solid": {"color": L("'#EEEEEE'")}}}}]}})

def col(entity, prop): return {"Column": {"Expression": {"SourceRef": {"Entity": entity}}, "Property": prop}}
def mea(prop): return {"Measure": {"Expression": {"SourceRef": {"Entity": "Sales"}}, "Property": prop}}
def proj(f):
    e = list(f.values())[0]; ent = e["Expression"]["SourceRef"]["Entity"]; p = e["Property"]
    return {"field": f, "queryRef": f"{ent}.{p}", "nativeQueryRef": p}

z = [0]
def visual(name, vtype, x, y, wd, ht, roles, objects=None, sort=None, container=None):
    z[0] += 1000
    v = {"visualType": vtype, "query": {"queryState": {r: {"projections": [proj(f) for f in fs]} for r, fs in roles.items()}},
         "drillFilterOtherVisuals": True}
    if sort: v["query"]["sortDefinition"] = {"sort": [{"field": sort[0], "direction": sort[1]}], "isDefaultSort": False}
    if objects: v["objects"] = objects
    if container: v["visualContainerObjects"] = container
    w(D / f"pages/{PAGE}/visuals/{name}/visual.json", {
        "$schema": f"{SCH}/item/report/definition/visualContainer/1.3.0/schema.json",
        "name": name, "position": {"x": x, "y": y, "z": z[0], "height": ht, "width": wd, "tabOrder": z[0]}, "visual": v})

color = lambda h: {"solid": {"color": L(f"'{h}'")}}
off = lambda: [{"properties": {"show": L("false")}}]
def title(measure):  # dynamic, insight-driven visual title
    return {"title": [{"properties": {"show": L("true"), "text": {"expr": mea(measure)}, "fontSize": L("11D"),
                                      "fontColor": color("#0F1E2B"), "bold": L("true")}}]}
def gradient(measure, lo="#B9E4E8", hi="#071B2B", mid="#167D8D"):
    return [{"properties": {"fill": {"solid": {"color": {"expr": {"FillRule": {"Input": mea(measure), "FillRule": {"linearGradient3": {
        "min": {"color": {"Literal": {"Value": f"'{lo}'"}}}, "mid": {"color": {"Literal": {"Value": f"'{mid}'"}}},
        "max": {"color": {"Literal": {"Value": f"'{hi}'"}}},
        "nullColoringStrategy": {"strategy": {"Literal": {"Value": "'asZero'"}}}}}}}}}}},
        "selector": {"data": [{"dataViewWildcard": {"matchingOption": 1}}]}}]
# grid (mirrors build_svg_v2.py)
X0, G = 96, 16
KPI_Y, KPI_CW = 92, 290
TREND = (96, 212, 760, 236); CAT = (872, 212, 384, 236)
BASKET = (96, 464, 376, 232); PRICE = (488, 464, 376, 232); CHAN = (880, 464, 376, 232)
inset = lambda b: (b[0]+24, b[1]+12, b[2]-32, b[3]-20)  # title starts just right of the teal accent bar

# button slicers (rounded pills, navy when selected) in the header; settings captured from Power BI Desktop
def sel(d): return {"selector": {"id": "default"}, **d}
for name, b, (ent, prop), cols, srt in [("slicer_channel", (724, 28, 196, 36), ("Channel Filter", "Option"), 3, "Ascending"),
                                        ("slicer_year", (936, 28, 320, 36), ("Year Filter", "Option"), 5, "Ascending")]:
    visual(name, "advancedSlicerVisual", *b, {"Values": [col(ent, prop)]},
           objects={"general": [{"properties": {"filter": {"filter": {"Version": 2, "From": [{"Name": "f", "Entity": ent, "Type": 0}],
                        "Where": [{"Condition": {"In": {"Expressions": [{"Column": {"Expression": {"SourceRef": {"Source": "f"}}, "Property": prop}}],
                                                        "Values": [[L("'All'")["expr"]]]}}}]}}}}],
                    "selection": [{"properties": {"singleSelect": L("true"), "selectAllCheckboxEnabled": L("false"), "strictSingleSelect": L("true")}}],
                    "layout": [{"properties": {"rowCount": L("1L"), "columnCount": L(f"{cols}L"), "cellPadding": L("0L")}}],
                    "shapeCustomRectangle": [sel({"properties": {"tileShape": L("'rectangleRoundedByPixel'"), "rectangleRoundedCurve": L("8L")}})],
                    "outline": [sel({"properties": {"show": L("false")}})],
                    "value": [sel({"properties": {"horizontalAlignment": L("'center'"), "fontSize": L("9D"), "labelDisplayUnits": L("1D")}})],
                    "padding": [sel({"properties": {"paddingSelection": L("'Custom'")}})]},
           sort=(col(ent, prop), srt),
           container={"background": [{"properties": {"show": L("true"), "color": color("#FFFFFF"), "transparency": L("0D")}}],
                      "border": [{"properties": {"show": L("true"), "color": color("#FFFFFF"), "radius": L("18D")}}],
                      "padding": [{"properties": {"top": L("2D"), "bottom": L("2D"), "left": L("4D"), "right": L("4D")}}]})

# KPI panel: value cards + delta text inside the background pills
for i, (m, d) in enumerate([("Total Revenue", "Delta Revenue"), ("Transactions", "Delta Transactions"),
                            ("Avg Order Value", "Delta AOV"), ("Units Sold", "Delta Units")]):
    cx = X0 + i*KPI_CW
    visual(f"kpi_{i+1}_value", "cardVisual", cx+68, 128, 200, 38, {"Data": [mea("KPI Revenue" if i == 0 else m)]},
           objects={"outline": [sel({"properties": {"show": L("false")}})],
                    "divider": [sel({"properties": {"show": L("false")}})],
                    "fillCustom": [{"properties": {"show": L("false")}}],
                    "label": [sel({"properties": {"show": L("false")}})],
                    "value": [sel({"properties": {"fontSize": L("20D"), "fontColor": color("#FFFFFF"), "labelDisplayUnits": L("1D"),
                                                  "horizontalAlignment": L("'left'")}})]})
    visual(f"kpi_{i+1}_delta", "card", cx+86, 166, 112, 20, {"Values": [mea(d)]},
           objects={"labels": [{"properties": {"color": color("#B9E4E8"), "fontSize": L("8D")}}], "categoryLabels": off()})

visual("trend_area", "areaChart", *inset(TREND), {"Category": [col("Date", "Month Start")], "Y": [mea("Revenue (Complete Months)")]},
       objects={"dataPoint": [{"properties": {"fill": color("#071B2B"), "transparency": L("80D")}}],
                "lineStyles": [{"properties": {"strokeWidth": L("2D"), "areaMatchStrokeColor": L("false"), "areaColor": color("#167D8D")}}],
                "valueAxis": [{"properties": {"start": L("0D"), "end": L("60000D"), "showAxisTitle": L("false"), "gridlineColor": color("#E4E8EA")}}],
                "categoryAxis": [{"properties": {"showAxisTitle": L("false"), "gridlineShow": L("false")}}],
                "legend": off()},
       container=title("Title Trend"))
visual("category_bar", "clusteredBarChart", *inset(CAT), {"Category": [col("Sales", "Category")], "Y": [mea("Total Revenue")]},
       objects={"dataPoint": gradient("Total Revenue"),
                "labels": [{"properties": {"show": L("true"), "labelDisplayUnits": L("1000D"), "labelPrecision": L("0D")}}],
                "valueAxis": off(), "categoryAxis": [{"properties": {"showAxisTitle": L("false"), "maxMarginFactor": L("40D")}}]},
       sort=(mea("Total Revenue"), "Descending"), container=title("Title Category"))
visual("basket_donut", "donutChart", *inset(BASKET), {"Category": [col("Sales", "Basket Size")], "Y": [mea("Total Revenue")]},
       objects={"legend": [{"properties": {"show": L("true"), "position": L("'Right'"), "showTitle": L("false")}}],
                "labels": [{"properties": {"labelStyle": L("'Percent of total'"), "percentageLabelPrecision": L("0D")}}]},
       container=title("Title Basket"))
visual("priceband_column", "clusteredColumnChart", *inset(PRICE), {"Category": [col("Sales", "Price Band")], "Y": [mea("Total Revenue")]},
       objects={"dataPoint": gradient("Total Revenue"),
                "labels": [{"properties": {"show": L("true"), "labelDisplayUnits": L("1000D"), "labelPrecision": L("0D")}}],
                "valueAxis": off(), "categoryAxis": [{"properties": {"showAxisTitle": L("false")}}]},
       sort=(col("Sales", "Price Band"), "Ascending"), container=title("Title Price"))
visual("channel_payment", "hundredPercentStackedBarChart", *inset(CHAN),
       {"Category": [col("Sales", "Channel")], "Series": [col("Sales", "Payment Method")], "Y": [mea("Total Revenue")]},
       objects={"legend": [{"properties": {"show": L("true"), "position": L("'Bottom'"), "showTitle": L("false")}}],
                "labels": [{"properties": {"show": L("true"), "labelPrecision": L("0D"), "color": color("#FFFFFF"), "detailColor": color("#FFFFFF")}},
                           {"properties": {"color": color("#0F1E2B"), "detailColor": color("#0F1E2B")},
                            "selector": {"data": [{"scopeId": {"Comparison": {"ComparisonKind": 0, "Left": col("Sales", "Payment Method"),
                                                                              "Right": {"Literal": {"Value": "'Digital Wallet'"}}}}}]}}],
                "valueAxis": off(),
                "categoryAxis": [{"properties": {"showAxisTitle": L("false")}}]},
       sort=(col("Sales", "Channel"), "Descending"), container=title("Title Channel"))
print("PBIP v5 written to", OUT)
