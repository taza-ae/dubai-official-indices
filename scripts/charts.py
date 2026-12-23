"""Draw the charts of dubai-official-indices from data/ as plain SVG. Standard library only.

  python scripts/charts.py

figures/  two neutral charts for encyclopaedias and newsrooms (CC BY 4.0), light background, fonts librsvg has.
img/      the same two charts in the repository's light and dark looks, for the README.
"""
import csv
import math
import os
from xml.sax.saxutils import escape

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FONT = "'DejaVu Sans', 'Liberation Sans', Arial, Helvetica, sans-serif"

THEMES = {
    "neutral": dict(bg="#ffffff", ink="#202122", ink2="#54595d", grid="#dcdcdc", a="#257de0", b="#f47230",
                    c="#00b894", d="#f2a600", panel="#ffffff"),
    "light": dict(bg="#f7fafb", ink="#0f2a3d", ink2="#4a5b68", grid="#dde4ea", a="#257de0", b="#f47230",
                  c="#00b894", d="#f2a600", panel="#ffffff"),
    "dark": dict(bg="#0c1820", ink="#e8f0f5", ink2="#a9b8c3", grid="#2a3a46", a="#5aa0f0", b="#ff8a50",
                 c="#3cc3a0", d="#f5bb3a", panel="#12222d"),
}


def t(s):
    return escape(str(s))


def write_if_changed(path, text):
    data = text.encode("utf-8")
    if os.path.exists(path):
        with open(path, "rb") as f:
            if f.read() == data:
                return
    with open(path, "wb") as f:
        f.write(data)
    print("written", os.path.relpath(path, ROOT))


def load():
    v = {}
    with open(os.path.join(ROOT, "data", "indices_long.csv"), newline="", encoding="utf-8") as f:
        for r in csv.DictReader(f):
            v.setdefault(r["series_id"], []).append((r["period"], r["period_start"][:7], float(r["value"])))
    return v


def qi(period):
    return int(period[:4]) * 4 + int(period[-1]) - 1


def mi(month):
    return int(month[:4]) * 12 + int(month[5:7]) - 1


MONTH_NAMES = ["January", "February", "March", "April", "May", "June", "July", "August", "September", "October",
               "November", "December"]


def quarter_words(period):
    """'2026-Q3' -> 'Q3 2026'."""
    return "%s %s" % (period[-2:], period[:4])


def month_words(month, short=False):
    """'2026-11' -> 'November 2026' or 'Nov 2026'."""
    name = MONTH_NAMES[int(month[5:7]) - 1]
    return "%s %s" % (name[:3] if short else name, month[:4])


def price_chart(v, th, credit):
    """Three panels: all homes, flats, villas. Both price indices set to 100 in Q1 2020."""
    W, H = 960, 505
    c = THEMES[th]
    last_q = v["ddse_rppi_all_q"][-1][0]
    out = ['<svg xmlns="http://www.w3.org/2000/svg" width="%d" height="%d" viewBox="0 0 %d %d" font-family="%s">'
           % (W, H, W, H, FONT),
           '<title>Dubai home prices: the two official indices, Q1 2020 = 100</title>',
           '<desc>Mo\'asher, the sales price index of the Dubai Land Department, and the Residential Property Price '
           'Index of the Dubai Data and Statistics Establishment, quarterly, both set to 100 in Q1 2020. All homes, '
           'flats and villas. From Q1 2020 to Q1 2024 all homes rose 45.6% and 44.2%, flats 49.3% and 34.2%, '
           'villas 65.8% and 72.6%.</desc>',
           '<rect width="%d" height="%d" fill="%s"/>' % (W, H, c["bg"]),
           '<text x="24" y="36" font-size="21" font-weight="bold" fill="%s">Dubai home prices: two official indices, Q1 2020 = 100</text>' % c["ink"],
           '<text x="24" y="60" font-size="14" fill="%s">Quarterly. Both cover Q1 2020 to Q1 2024; the open copy of Mo\'asher ends there, the DDSE index goes on to %s.</text>' % (c["ink2"], quarter_words(last_q))]
    # legend
    out.append('<line x1="24" x2="52" y1="86" y2="86" stroke="%s" stroke-width="3.5"/>' % c["a"])
    out.append('<text x="58" y="91" font-size="14" fill="%s">Mo\'asher sales price index (Dubai Land Department)</text>' % c["ink"])
    out.append('<line x1="430" x2="458" y1="86" y2="86" stroke="%s" stroke-width="3.5"/>' % c["b"])
    out.append('<text x="464" y="91" font-size="14" fill="%s">Residential Property Price Index (Dubai Data and Statistics Establishment)</text>' % c["ink"])
    panels = [("all", "All homes"), ("flats", "Flats"), ("villas", "Villas")]
    pw, ph, top, left0, gap = 290, 290, 120, 40, 25
    lo, hi = 88, 225
    q0, q1 = qi("2020-Q1"), qi(last_q)
    for k, (seg, name) in enumerate(panels):
        x0 = left0 + k * (pw + gap)
        out.append('<rect x="%d" y="%d" width="%d" height="%d" rx="10" fill="%s"/>' % (x0 - 10, top - 8, pw + 16, ph + 44, c["panel"]))
        X = lambda q: x0 + 30 + (pw - 40) * (q - q0) / (q1 - q0)
        Y = lambda y: top + 26 + (ph - 50) * (1 - (y - lo) / (hi - lo))
        out.append('<text x="%d" y="%d" font-size="16" font-weight="bold" fill="%s">%s</text>' % (x0 + 2, top + 14, c["ink"], name))
        for g in range(100, 221, 40):
            out.append('<line x1="%.1f" x2="%.1f" y1="%.1f" y2="%.1f" stroke="%s"/>' % (X(q0), X(q1), Y(g), Y(g), c["grid"]))
            out.append('<text x="%.1f" y="%.1f" font-size="12" text-anchor="end" fill="%s">%d</text>' % (X(q0) - 6, Y(g) + 4, c["ink2"], g))
        for yr in (2020, 2022, 2024, 2026):
            q = yr * 4
            out.append('<text x="%.1f" y="%.1f" font-size="12" text-anchor="middle" fill="%s">%d</text>' % (X(q), Y(lo) + 18, c["ink2"], yr))
        res = []
        for sid, col in (("dld_mo_asher_sales_%s_q" % seg, c["a"]), ("ddse_rppi_%s_q" % seg, c["b"])):
            pts = [(qi(p), val) for p, _, val in v[sid] if qi(p) >= q0]
            ref = pts[0][1]
            d = "".join(("M" if i == 0 else "L") + "%.1f,%.1f" % (X(q), Y(100 * val / ref)) for i, (q, val) in enumerate(pts))
            out.append('<path d="%s" fill="none" stroke="%s" stroke-width="3" stroke-linejoin="round"/>' % (d, col))
            at24 = [100 * val / ref for q, val in pts if q == qi("2024-Q1")][0]
            res.append((col, at24))
            out.append('<circle cx="%.1f" cy="%.1f" r="4" fill="%s"/>' % (X(qi("2024-Q1")), Y(at24), col))
        (ca, va), (cb, vb) = res
        out.append('<text x="%d" y="%d" font-size="13" fill="%s">Q1 2020 to Q1 2024: <tspan font-weight="bold" fill="%s">+%.1f%%</tspan> and <tspan font-weight="bold" fill="%s">+%.1f%%</tspan></text>'
                   % (x0 + 2, top + ph + 22, c["ink2"], ca, va - 100, cb, vb - 100))
    out.append('<text x="24" y="%d" font-size="12" fill="%s">Values as published, divided by their Q1 2020 value. Mo\'asher is smoothed over 5 quarters by its publisher.</text>' % (H - 30, c["ink2"]))
    out.append('<text x="24" y="%d" font-size="12" fill="%s">%s</text>' % (H - 12, c["ink2"], t(credit)))
    out.append("</svg>")
    return "\n".join(out) + "\n"


def rent_chart(v, th, credit):
    W, H = 960, 470
    c = THEMES[th]
    series = [("ddse_rent_units_new_m", "Flats, new leases", c["a"], ""),
              ("ddse_rent_units_renew_m", "Flats, renewals", c["a"], ' stroke-dasharray="7 5"'),
              ("ddse_rent_villas_new_m", "Villas, new leases", c["b"], ""),
              ("ddse_rent_villas_renew_m", "Villas, renewals", c["b"], ' stroke-dasharray="7 5"')]
    first_m, last_m = v[series[0][0]][0][1], v[series[0][0]][-1][1]
    values = [val for sid, _, _, _ in series for _, _, val in v[sid]]
    out = ['<svg xmlns="http://www.w3.org/2000/svg" width="%d" height="%d" viewBox="0 0 %d %d" font-family="%s">'
           % (W, H, W, H, FONT),
           '<title>Dubai rents: new leases and renewals, Residential Rent Price Index, 2024 = 100</title>',
           '<desc>Residential Rent Price Index of the Dubai Data and Statistics Establishment, from Ejari, monthly, '
           '%s to %s, base 2024 = 100, as published. Four lines: new leases and renewals, for flats and for '
           'villas.</desc>' % (month_words(first_m), month_words(last_m)),
           '<rect width="%d" height="%d" fill="%s"/>' % (W, H, c["bg"]),
           '<text x="24" y="36" font-size="21" font-weight="bold" fill="%s">Dubai rents: new leases and renewals, 2024 = 100</text>' % c["ink"],
           '<text x="24" y="60" font-size="14" fill="%s">Residential Rent Price Index (Dubai Data and Statistics Establishment, from Ejari), monthly, as published.</text>' % c["ink2"]]
    m0, m1 = mi(first_m), mi(last_m)
    L, R, T, B = 70, 200, 90, 70
    lo, hi = math.floor(min(values)) - 1, math.ceil(max(values)) + 2
    X = lambda m: L + (W - L - R) * (m - m0) / (m1 - m0)
    Y = lambda y: T + (H - T - B) * (1 - (y - lo) / (hi - lo))
    out.append('<rect x="%d" y="%d" width="%d" height="%d" rx="10" fill="%s"/>' % (L - 50, T - 14, W - L - R + 190, H - T - B + 42, c["panel"]))
    for g in range(4 * (lo // 4 + 1), hi, 4):
        out.append('<line x1="%.1f" x2="%.1f" y1="%.1f" y2="%.1f" stroke="%s"/>' % (X(m0), X(m1), Y(g), Y(g), c["grid"]))
        out.append('<text x="%.1f" y="%.1f" font-size="12" text-anchor="end" fill="%s">%d</text>' % (X(m0) - 8, Y(g) + 4, c["ink2"], g))
    for m, lab in ((m, month_words("%04d-%02d" % (m // 12, m % 12 + 1), short=True))
                   for m in range(m0, m1 + 1) if m % 6 == 0):
        out.append('<text x="%.1f" y="%.1f" font-size="12" text-anchor="middle" fill="%s">%s</text>' % (X(m), Y(lo) + 20, c["ink2"], lab))
    ends = []
    for sid, name, col, dash in series:
        pts = [(mi(ms), val) for _, ms, val in v[sid]]
        d = "".join(("M" if i == 0 else "L") + "%.1f,%.1f" % (X(m), Y(val)) for i, (m, val) in enumerate(pts))
        out.append('<path d="%s" fill="none" stroke="%s" stroke-width="3"%s stroke-linejoin="round"/>' % (d, col, dash))
        ends.append([Y(pts[-1][1]), name, col, pts[-1][1]])
    ends.sort()
    for i in range(1, len(ends)):
        if ends[i][0] - ends[i - 1][0] < 17:
            ends[i][0] = ends[i - 1][0] + 17
    for y, name, col, val in ends:
        out.append('<text x="%.1f" y="%.1f" font-size="13" fill="%s"><tspan font-weight="bold">%.2f</tspan> %s</text>' % (X(m1) + 8, y + 4, col, val, t(name)))
    out.append('<text x="24" y="%d" font-size="12" fill="%s">A value of 115 means rents 15%% above their 2024 average. Data: Dubai Data and Statistics Establishment, Dubai Data portal.</text>' % (H - 30, c["ink2"]))
    out.append('<text x="24" y="%d" font-size="12" fill="%s">%s</text>' % (H - 12, c["ink2"], t(credit)))
    out.append("</svg>")
    return "\n".join(out) + "\n"


def main():
    v = load()
    credit = "Chart: Taza (taza.ae), dubai-official-indices, CC BY 4.0. Index values: their publishers, Dubai Open Data Licence."
    write_if_changed(os.path.join(ROOT, "figures", "Dubai_official_house_price_indices_2020_2024.svg"), price_chart(v, "neutral", credit))
    write_if_changed(os.path.join(ROOT, "figures", "Dubai_rent_price_index_new_and_renewal.svg"), rent_chart(v, "neutral", credit))
    for th in ("light", "dark"):
        write_if_changed(os.path.join(ROOT, "img", "prices-%s.svg" % th), price_chart(v, th, "taza.ae · dubai-official-indices"))
        write_if_changed(os.path.join(ROOT, "img", "rents-%s.svg" % th), rent_chart(v, th, "taza.ae · dubai-official-indices"))


if __name__ == "__main__":
    main()
