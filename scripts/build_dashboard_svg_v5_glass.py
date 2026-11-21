"""v5 GLASSMORPHISM dashboard design (from v4 layout) for Project 01, applying How to Power BI design principles.
Writes p01v2_mockup.svg (with sample data) and p01v2_background.svg (Power BI canvas image)."""
import math, sys

C = dict(forest='#071B2B', forest2='#0F2D45', sage='#167D8D', sageL='#B9E4E8', wheat='#B9E4E8', cream='#B9E4E8',
         canvas='#071B2B', card='url(#glass)', line='#FFFFFF', ink='#FFFFFF', muted='#9FC9CF', tint='#E6F4F5', honey='#B9E4E8',
         bar0='#EEEEEE', bar1='#B9E4E8', bar2='#167D8D')
GLASS = 'stroke="url(#gstroke)" stroke-width="1" filter="url(#sh)"'
HF, BF = 'Outfit', 'DM Sans'
# ---------------- grid (px) ----------------
SB = 72                      # sidebar width
X0, XR = 96, 1256            # content left / right edge  (24px right margin)
W = XR - X0                  # 1160
G = 16                       # gutter
KPI = dict(x=X0, y=92, w=W, h=104)
R2 = dict(y=212, h=236); R3 = dict(y=464, h=232)
TREND = dict(x=X0, y=R2['y'], w=760, h=R2['h'])
CAT = dict(x=X0 + 760 + G, y=R2['y'], w=W - 760 - G, h=R2['h'])
w3 = (W - 2*G) // 3          # 376
BASKET = dict(x=X0, y=R3['y'], w=w3, h=R3['h'])
PRICE = dict(x=X0 + w3 + G, y=R3['y'], w=w3, h=R3['h'])
CHAN = dict(x=X0 + 2*(w3 + G), y=R3['y'], w=w3, h=R3['h'])
SLICE_CH = dict(x=724, y=28, w=196, h=36)
SLICE_YR = dict(x=936, y=28, w=320, h=36)

def esc(s): return s.replace('&', '&amp;').replace('<', '&lt;').replace('>', '&gt;')
def t(x, y, s, size, color, weight=400, fam=BF, anchor='start', ls=None):
    extra = f' letter-spacing="{ls}"' if ls else ''
    return (f'<text x="{x:.1f}" y="{y:.1f}" font-family="{fam}" font-size="{size}" font-weight="{weight}" '
            f'fill="{color}" text-anchor="{anchor}"{extra}>{esc(s)}</text>')
def rect(x, y, w, h, fill, rx=0, extra=''):
    return f'<rect x="{x:.1f}" y="{y:.1f}" width="{w:.1f}" height="{h:.1f}" rx="{rx}" fill="{fill}" {extra}/>'
def card(b, name, body=''):
    # accent bar is static, so it lives in the background too; the title text comes from Power BI
    return (f'<g id="{esc(name)}">' + rect(b['x'], b['y'], b['w'], b['h'], C['card'], 18, GLASS)
            + rect(b['x']+20, b['y']+20, 4, 16, C['wheat'], 2) + body + '</g>')
def ctitle(b, s): return t(b['x']+32, b['y']+33, s, 14, C['ink'], 600, HF)
def icon(path, x, y, size=20, color='#071B2B', sw=1.8):
    s = size/24
    return (f'<g transform="translate({x:.1f},{y:.1f}) scale({s:.4f})" fill="none" stroke="{color}" '
            f'stroke-width="{sw/s*s:.2f}" stroke-linecap="round" stroke-linejoin="round">{path}</g>')

# Simple line icons (24x24 grid)
I = {
 'grid': '<rect x="3" y="3" width="7" height="7" rx="1.5"/><rect x="14" y="3" width="7" height="7" rx="1.5"/><rect x="3" y="14" width="7" height="7" rx="1.5"/><rect x="14" y="14" width="7" height="7" rx="1.5"/>',
 'box': '<path d="M21 8 12 3 3 8v8l9 5 9-5z"/><path d="M3 8l9 5 9-5M12 13v8"/>',
 'users': '<circle cx="9" cy="8" r="3.5"/><path d="M2.5 20c0-3.6 2.9-6 6.5-6s6.5 2.4 6.5 6"/><path d="M16 4.6a3.5 3.5 0 0 1 0 6.8M18 14.3c2.1.7 3.5 2.8 3.5 5.7"/>',
 'info': '<circle cx="12" cy="12" r="9"/><path d="M12 11v6M12 7.5v.5"/>',
 'coin': '<circle cx="12" cy="12" r="9"/><path d="M15 9.2c-.5-1-1.6-1.6-3-1.6-1.8 0-3 .9-3 2.2 0 3.2 6 1.6 6 4.6 0 1.4-1.3 2.3-3 2.3-1.5 0-2.7-.7-3.1-1.8M12 6v1.6M12 16.7V18"/>',
 'receipt': '<path d="M6 3h12v18l-3-2-3 2-3-2-3 2z"/><path d="M9 8h6M9 12h6M9 16h3"/>',
 'basket': '<path d="M3 9h18l-2 10a2 2 0 0 1-2 1.6H7A2 2 0 0 1 5 19z"/><path d="M8 9l3-6M16 9l-3-6M9 13v4M15 13v4"/>',
 'cube': '<path d="M12 2.8 20.5 7.5v9L12 21.2 3.5 16.5v-9z"/><path d="M3.5 7.5 12 12.2l8.5-4.7M12 12.2v9"/>',
 'bag': '<path d="M5 8h14l-1 12H6z"/><path d="M9 8V6a3 3 0 0 1 6 0v2"/>',
 'leaf': '<path d="M5 19c0-8 5-13 14-14 0 9-5 14-13 14"/><path d="M5 19c3-4 6-6.5 9-8"/>',
}

def build(mock=True):
    o = ['<svg xmlns="http://www.w3.org/2000/svg" width="1280" height="720" viewBox="0 0 1280 720">',
         '<defs><filter id="sh" x="-10%" y="-10%" width="120%" height="130%">'
         '<feDropShadow dx="0" dy="8" stdDeviation="12" flood-color="#000000" flood-opacity="0.25"/></filter>'
         '<linearGradient id="stage" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#0B2A40"/><stop offset="0.55" stop-color="#071B2B"/><stop offset="1" stop-color="#04111C"/></linearGradient>'
         '<radialGradient id="blobT"><stop offset="0" stop-color="#167D8D" stop-opacity="0.85"/><stop offset="1" stop-color="#167D8D" stop-opacity="0"/></radialGradient>'
         '<radialGradient id="blobA"><stop offset="0" stop-color="#B9E4E8" stop-opacity="0.45"/><stop offset="1" stop-color="#B9E4E8" stop-opacity="0"/></radialGradient>'
         '<linearGradient id="glass" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#FFFFFF" stop-opacity="0.16"/><stop offset="1" stop-color="#FFFFFF" stop-opacity="0.05"/></linearGradient>'
         '<linearGradient id="glassHi" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#FFFFFF" stop-opacity="0.22"/><stop offset="1" stop-color="#FFFFFF" stop-opacity="0.08"/></linearGradient>'
         '<linearGradient id="gstroke" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#FFFFFF" stop-opacity="0.45"/><stop offset="1" stop-color="#FFFFFF" stop-opacity="0.08"/></linearGradient>'
         f'<linearGradient id="sbg" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{C["forest2"]}"/>'
         f'<stop offset="1" stop-color="{C["forest"]}"/></linearGradient>'
         f'<linearGradient id="kpig" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#0D2A40"/><stop offset="1" stop-color="#071B2B"/></linearGradient>'
         f'<linearGradient id="area" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#B9E4E8" stop-opacity="0.40"/>'
         f'<stop offset="1" stop-color="#B9E4E8" stop-opacity="0.0"/></linearGradient></defs>']
    o.append(f'<g id="P01 v5 Glass {"Mockup" if mock else "Background"}">')
    o.append('<g id="Stage">' + rect(0, 0, 1280, 720, 'url(#stage)')
             + '<ellipse cx="1120" cy="90" rx="380" ry="300" fill="url(#blobT)"/>'
             + '<ellipse cx="300" cy="680" rx="420" ry="280" fill="url(#blobT)"/>'
             + '<ellipse cx="760" cy="400" rx="300" ry="220" fill="url(#blobA)"/>'
             + '<ellipse cx="80" cy="60" rx="220" ry="180" fill="url(#blobA)"/></g>')
    # ---- sidebar
    o.append('<g id="Sidebar">' + rect(0, 0, SB, 720, 'url(#glass)', 0, 'stroke="url(#gstroke)" stroke-width="1"'))
    o.append(rect(16, 20, 40, 40, C['honey'], 10) + icon(I['bag'], 26, 30, 20, C['forest'], 2.2))
    o.append(rect(14, 104, 44, 44, '#FFFFFF', 12, 'fill-opacity="0.12"') + icon(I['grid'], 25, 115, 22, '#FFFFFF'))
    o.append(rect(14, 104, 3, 44, C['honey'], 1.5))
    o.append('</g>')
    # ---- header (title free-standing, no box)
    o.append(t(X0, 50, 'Retail Sales Performance', 26, '#FFFFFF', 700, HF))
    o.append(t(X0, 72, 'Grocery & home retail  ·  Jan 2022 – Jan 2025', 12, C['muted']))
    if mock:  # button slicers (rendered by Power BI in the live report)
        for b, items in [(SLICE_CH, ['All', 'Online', 'In-store']), (SLICE_YR, ['All', '2022', '2023', '2024', '2025'])]:
            o.append(rect(b['x'], b['y'], b['w'], b['h'], 'url(#glass)', 18, 'stroke="url(#gstroke)" stroke-width="1"'))
            sw = (b['w'] - 8) / len(items)
            for i, s in enumerate(items):
                sx = b['x'] + 4 + i*sw
                if i == 0: o.append(rect(sx, b['y']+4, sw, b['h']-8, '#B9E4E8', 14))
                o.append(t(sx + sw/2, b['y']+23, s, 12, '#071B2B' if i == 0 else '#FFFFFF', 600 if i == 0 else 500, anchor='middle'))
    # ---- KPI panel: one shared surface, 4 cells
    k = KPI
    o.append('<g id="KPI Panel">' + rect(k['x'], k['y'], k['w'], k['h'], 'url(#glassHi)', 18, GLASS))
    cw = k['w'] / 4
    kd = [('coin', 'Total Revenue', '$1.55M', '▲ 6.8%', 'vs 2023'), ('receipt', 'Transactions', '11,971', '▲ 6.0%', 'vs 2023'),
          ('basket', 'Avg Order Value', '$129.65', '▲ 0.8%', 'vs 2023'), ('cube', 'Units Sold', '66,276', '▲ 5.7%', 'vs 2023')]
    for i, (ic, lab, val, d, dl) in enumerate(kd):
        cx = k['x'] + i*cw
        if i: o.append(rect(cx, k['y']+22, 1, k['h']-44, '#FFFFFF', 0, 'fill-opacity="0.16"'))
        o.append(f'<circle cx="{cx+46:.1f}" cy="{k["y"]+52}" r="24" fill="#B9E4E8" fill-opacity="0.16" stroke="#FFFFFF" stroke-opacity="0.25"/>' + icon(I[ic], cx+34, k['y']+40, 24, C['honey']))
        o.append(t(cx+86, k['y']+34, lab, 12, '#B9E4E8', 500))
        o.append(rect(cx+86, k['y']+74, 112, 20, '#FFFFFF', 10, 'fill-opacity="0.14"'))
        if mock:
            o.append(t(cx+86, k['y']+64, val, 26, '#FFFFFF', 700, HF))
            o.append(t(cx+142, k['y']+88, f'{d} {dl}', 11, C['honey'], 600, anchor='middle'))
    o.append('</g>')
    # ---- Trend card (area chart, axis from zero)
    b = TREND; body = ''
    if mock:
        body += ctitle(b, 'Monthly revenue · 2024 closed +6.8% vs 2023')
        m = [52912,43326,40996,40442,40348,42576,44472,41334,46114,38355,41256,38201,48052,39214,38534,38906,40480,42474,
             45632,38592,41069,38322,37014,43021,47908,37145,42862,46271,43766,44721,41405,43362,42162,42736,44076,48466]
        px0, py0, pw, ph, mx = b['x']+56, b['y']+56, b['w']-80, 140, 60000
        for v in (0, 20, 40, 60):
            gy = py0 + ph - v*1000/mx*ph
            body += rect(px0, gy, pw, 1, C['line'], 0, 'fill-opacity="0.12"') + t(px0-10, gy+4, f'{v}K' if v else '0', 10, C['muted'], anchor='end')
        pts = [(px0 + i/(len(m)-1)*pw, py0 + ph - v/mx*ph) for i, v in enumerate(m)]
        d = 'M' + ' L'.join(f'{a:.1f} {c:.1f}' for a, c in pts)
        body += f'<path d="{d} L{px0+pw:.1f} {py0+ph} L{px0} {py0+ph} Z" fill="url(#area)"/>'
        body += f'<path d="{d}" fill="none" stroke="#B9E4E8" stroke-width="2.2" stroke-linejoin="round"/>'
        # highlight best month
        bi = max(range(len(m)), key=lambda i: m[i]); bx, by = pts[bi]
        body += f'<circle cx="{bx:.1f}" cy="{by:.1f}" r="4" fill="#071B2B" stroke="#B9E4E8" stroke-width="2"/>'
        body += t(bx+8, by-6, 'Peak $52.9K', 10, '#FFFFFF', 600)
        for i, y in enumerate(['2022', '2023', '2024']):
            body += t(px0 + (i+0.5)*pw/3, py0+ph+20, y, 10, C['muted'], 500, anchor='middle')
    o.append(card(b, 'Card Trend', body))
    # ---- Category bars (gradient by value, labels instead of axis)
    b = CAT; body = ''
    if mock:
        body += ctitle(b, 'Butchers leads · categories within 16%')
        cats = [('Butchers',208118),('Electric household',203814),('Beverages',197048),('Furniture',195310),
                ('Food',194812),('Computers & acc.',190693),('Patisserie',182166),('Milk Products',180112)]
        lo, hi = cats[-1][1], cats[0][1]
        def mix(f):  # aqua -> teal -> navy
            stops = [(0x16, 0x7D, 0x8D), (0x7F, 0xC4, 0xCC), (0xEE, 0xEE, 0xEE)]
            a, c, g = (stops[0], stops[1], f*2) if f < 0.5 else (stops[1], stops[2], (f-0.5)*2)
            return '#%02X%02X%02X' % tuple(round(a[j] + (c[j]-a[j])*g) for j in range(3))
        for i, (n, v) in enumerate(cats):
            y = b['y'] + 54 + i*21.5; bw = v/hi*170
            body += t(b['x']+20, y+11, n, 11, C['ink']) + rect(b['x']+138, y+1, bw, 13, mix((v-lo)/(hi-lo)), 3)
            body += t(b['x']+144+bw, y+11, f'${v/1000:.0f}K', 10, C['ink'], 600)
    o.append(card(b, 'Card Category', body))
    # ---- Basket donut
    b = BASKET; body = ''
    if mock:
        body += ctitle(b, 'Large baskets: 30% of orders → 49% of revenue')
        parts = [('Large (8–10)', .4917, C['bar0']), ('Medium (4–7)', .4021, C['bar1']), ('Small (1–3)', .1062, C['bar2'])]
        cx, cy, R, r0, a0 = b['x']+96, b['y']+136, 62, 40, -math.pi/2
        for n, f, col in parts:
            a1 = a0 + 2*math.pi*f; lg = 1 if a1-a0 > math.pi else 0
            P = lambda rr, a: (cx+rr*math.cos(a), cy+rr*math.sin(a))
            (x1, y1), (x2, y2), (x3, y3), (x4, y4) = P(R, a0), P(R, a1), P(r0, a1), P(r0, a0)
            body += (f'<path d="M{x1:.2f} {y1:.2f} A{R} {R} 0 {lg} 1 {x2:.2f} {y2:.2f} L{x3:.2f} {y3:.2f} '
                     f'A{r0} {r0} 0 {lg} 0 {x4:.2f} {y4:.2f} Z" fill="{col}"/>'); a0 = a1
        for i, (n, f, col) in enumerate(parts):
            yy = b['y'] + 104 + i*30
            body += f'<circle cx="{b["x"]+190}" cy="{yy}" r="5" fill="{col}"/>' + t(b['x']+202, yy+4, n, 12, C['ink'])
            body += t(b['x']+b['w']-20, yy+4, f'{f:.0%}', 12, C['ink'], 600, anchor='end')
    o.append(card(b, 'Card Basket', body))
    # ---- Price band columns (gradient)
    b = PRICE; body = ''
    if mock:
        body += ctitle(b, 'Premium items: 32% of orders → 49% of revenue')
        pb = [('Budget <15', 167793, C['bar2']), ('Mid 15–30', 618012, C['bar1']), ('Premium 30+', 766266, C['bar0'])]
        for i, (n, v, col) in enumerate(pb):
            h = v/800000*112; x = b['x'] + 44 + i*104
            body += rect(x, b['y']+186-h, 80, h, col, 6) + t(x+40, b['y']+180-h, f'${v/1000:.0f}K', 11, C['ink'], 600, anchor='middle')
            body += t(x+40, b['y']+208, n, 11, C['muted'], anchor='middle')
    o.append(card(b, 'Card Price', body))
    # ---- Channel x payment (100% stacked)
    b = CHAN; body = ''
    if mock:
        body += ctitle(b, 'Online edges In-store: 51% of revenue')
        rows = [('Online', [34.8, 33.0, 32.2]), ('In-store', [34.5, 32.4, 33.2])]
        cols = [C['bar0'], C['bar1'], C['bar2']]
        for i, (n, sh) in enumerate(rows):
            y = b['y'] + 76 + i*52; x = b['x'] + 88; tw = b['w'] - 108
            body += t(b['x']+20, y+18, n, 12, C['ink'], 500)
            for j, s in enumerate(sh):
                ww = tw*s/100; body += rect(x, y, ww-2, 28, cols[j], 4)
                body += t(x+ww/2, y+18, f'{s:.0f}%', 11, '#071B2B' if j < 2 else '#FFFFFF', 600, anchor='middle'); x += ww
        for j, p in enumerate(['Cash', 'Credit Card', 'Digital Wallet']):
            body += f'<circle cx="{b["x"]+26+j*104}" cy="{b["y"]+204}" r="5" fill="{cols[j]}"/>' + t(b['x']+36+j*104, b['y']+208, p, 11, C['ink'])
    o.append(card(b, 'Card Channel', body))
    o.append('</g></svg>')
    return ''.join(o)

if __name__ == '__main__':
    out = sys.argv[1]
    for mock, name in [(True, 'mockup'), (False, 'background')]:
        open(f'{out}/p01v5_glass_{name}.svg', 'w', encoding='utf-8').write(build(mock))
