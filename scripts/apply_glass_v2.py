"""Apply the v5 Glassmorphism design to the 'Retail Sales Performance V2' Power BI project (PBIR).
Run from the powerbi folder:  python apply_glass_v2.py <path to p01v5_glass_background.png>"""
import json, sys, shutil, glob, os

R = 'Retail Sales Performance V2.Report'
RES = f'{R}/StaticResources/RegisteredResources'
VIS = f'{R}/definition/pages/overview/visuals'
BG, THEME = 'retail_background_v5_glass.png', 'NavyTealGlass.json'
WHITE, AQUA, TEAL, GRAY, NAVY, SOFT = '#FFFFFF', '#B9E4E8', '#167D8D', '#EEEEEE', '#071B2B', '#CFE7EA'

L = lambda v: {"expr": {"Literal": {"Value": v}}}
col = lambda c: {"solid": {"color": L(f"'{c}'")}}
def load(p): return json.load(open(p, encoding='utf-8'))
def save(p, d): open(p, 'w', encoding='utf-8').write(json.dumps(d, indent=2))
def series(entity, prop, value):  # selector for one category / series value
    return {"data": [{"scopeId": {"Comparison": {"ComparisonKind": 0,
            "Left": {"Column": {"Expression": {"SourceRef": {"Entity": entity}}, "Property": prop}},
            "Right": {"Literal": {"Value": f"'{value}'"}}}}}]}
def grad(lo, mid, hi):
    return {"solid": {"color": {"expr": {"FillRule": {
        "Input": {"Measure": {"Expression": {"SourceRef": {"Entity": "Sales"}}, "Property": "Total Revenue"}},
        "FillRule": {"linearGradient3": {"min": {"color": {"Literal": {"Value": f"'{lo}'"}}},
                                         "mid": {"color": {"Literal": {"Value": f"'{mid}'"}}},
                                         "max": {"color": {"Literal": {"Value": f"'{hi}'"}}},
                                         "nullColoringStrategy": {"strategy": {"Literal": {"Value": "'asZero'"}}}}}}}}}}

# 1. background image + theme
shutil.copyfile(sys.argv[1], f'{RES}/{BG}')
theme = {
    "name": "Navy Teal Glass",
    "dataColors": [AQUA, GRAY, TEAL, "#7FC4CC", "#0D4F5C", "#5E7F8F", "#E4E8EA", "#2E4A5F"],
    "foreground": WHITE, "foregroundNeutralSecondary": "#9FC9CF", "background": NAVY,
    "backgroundLight": "#0F2D45", "tableAccent": AQUA, "good": AQUA, "bad": "#E8A08C", "neutral": "#9FC9CF",
    "textClasses": {"callout": {"fontSize": 20, "fontFace": "Segoe UI Semibold", "color": WHITE},
                    "title": {"fontSize": 11, "fontFace": "Segoe UI Semibold", "color": WHITE},
                    "label": {"fontSize": 9, "fontFace": "Segoe UI", "color": SOFT}},
    "visualStyles": {"*": {"*": {
        "background": [{"show": False}], "border": [{"show": False}], "dropShadow": [{"show": False}],
        "visualHeader": [{"show": False}], "title": [{"show": False}],
        "categoryAxis": [{"labelColor": {"solid": {"color": SOFT}}}],
        "valueAxis": [{"labelColor": {"solid": {"color": SOFT}}}],
        "legend": [{"labelColor": {"solid": {"color": WHITE}}}]}}}}
save(f'{RES}/{THEME}', theme)

rep = load(f'{R}/definition/report.json')
rep['themeCollection']['customTheme']['name'] = THEME
items = rep['resourcePackages'][0]['items']
for it in items:
    if it['type'] == 'CustomTheme': it['name'] = it['path'] = THEME
    if it['type'] == 'Image' and it['name'].startswith('retail_background'): it['name'] = it['path'] = BG
save(f'{R}/definition/report.json', rep)

pg = f'{R}/definition/pages/overview/page.json'; p = load(pg)
img = p['objects']['background'][0]['properties']['image']['image']
img['name'] = L(f"'{BG}'"); img['url']['expr']['ResourcePackageItem']['ItemName'] = BG
p['objects']['outspace'][0]['properties']['color'] = col(NAVY)
save(pg, p)

# 2. visuals
def edit(name, fn):
    f = f'{VIS}/{name}/visual.json'; v = load(f); fn(v['visual']); save(f, v)

def white_title(vi):
    for t in vi.get('visualContainerObjects', {}).get('title', []):
        t['properties']['fontColor'] = col(WHITE)

def labels(vi, color):
    for l in vi['objects'].setdefault('labels', [{"properties": {}}]):
        if 'selector' not in l: l['properties']['color'] = col(color)

def axes(vi):
    o = vi['objects']
    for a in ('categoryAxis', 'valueAxis'):
        for e in o.get(a, []): e['properties']['labelColor'] = col(SOFT)

def trend(vi):
    o = vi['objects']; white_title(vi); axes(vi)
    o['dataPoint'][0]['properties']['fill'] = col(AQUA)
    o['lineStyles'][0]['properties']['areaColor'] = col(AQUA)
    o['valueAxis'][0]['properties']['gridlineColor'] = col('#2A4558')
edit('trend_area', trend)

def bars(vi):
    o = vi['objects']; white_title(vi); axes(vi)
    o['dataPoint'][0]['properties']['fill'] = grad(TEAL, '#7FC4CC', GRAY)
    labels(vi, WHITE)
edit('category_bar', bars); edit('priceband_column', bars)

def donut(vi):
    o = vi['objects']; white_title(vi); labels(vi, WHITE)
    o['legend'][0]['properties']['labelColor'] = col(WHITE)
    o['dataPoint'] = [{"properties": {"fill": col(c)}, "selector": series('Sales', 'Basket Size', v)}
                      for v, c in [('Large (8-10)', GRAY), ('Medium (4-7)', AQUA), ('Small (1-3)', TEAL)]]
edit('basket_donut', donut)

def channel(vi):
    o = vi['objects']; white_title(vi); axes(vi)
    o['legend'][0]['properties']['labelColor'] = col(WHITE)
    o['dataPoint'] = [{"properties": {"fill": col(c)}, "selector": series('Sales', 'Payment Method', v)}
                      for v, c in [('Cash', GRAY), ('Credit Card', AQUA), ('Digital Wallet', TEAL)]]
    for l in o['labels']:   # dark text on light segments, white on teal
        dark = 'selector' not in l
        l['properties']['color'] = l['properties']['detailColor'] = col(NAVY if dark else WHITE)
edit('channel_payment', channel)

def slicer(vi):
    vco = vi['visualContainerObjects']
    vco['background'][0]['properties']['color'] = col(WHITE)
    vco['background'][0]['properties']['transparency'] = L('88D')
    vco['border'][0]['properties']['color'] = col('#5E7F8F')
    o = vi['objects']   # pills: transparent by default, aqua with navy bold text when selected
    o['fillCustom'] = [{"properties": {"show": L("true"), "fillColor": col(WHITE), "transparency": L("100D")}, "selector": {"id": "default"}},
                       {"properties": {"fillColor": col(AQUA), "transparency": L("0D")}, "selector": {"id": "selection:selected"}}]
    base = o['value'][0]; base['properties']['fontColor'] = col(WHITE)
    o['value'] = [base, {"properties": {"fontColor": col(NAVY), "bold": L("true")}, "selector": {"id": "selection:selected"}}]
edit('slicer_channel', slicer); edit('slicer_year', slicer)
print('glass design applied')
