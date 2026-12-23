"""Build the tidy tables of dubai-official-indices from the three official files in sources/.

Run from the repository root:  python scripts/build.py
Reads only sources/ and writes data/, results/ and docs/data.json. Standard library only.
"""
import csv
import json
import math
import os
from collections import OrderedDict

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = os.path.join(ROOT, "sources")
DLD_FILE = "residential_sale_index_2026-11-01_18-18-19_0001.csv"
PRICE_FILE = "residential_price_index_base2024.csv"
RENT_FILE = "residential_rent_index_base2024.csv"
RETRIEVED_FILE = "retrieved.json"    # file name -> the day it was read from the portal (kept by fetch.py)

INDICES = OrderedDict([
    ("dld_mo_asher_sales", dict(
        publisher="Dubai Land Department (DLD), with Property Finder",
        index_name="Residential Sales Price Index (Mo'asher)",
        kind="price",
        dataset="Dubai Data portal: residential_sale_index (DLD)",
        base="January 2012 = 1 (monthly); Q1 2012 = 1 (quarterly); 2012 = 1 (yearly)",
        url="https://dubailand.gov.ae/en/open-data/residential-properties-price-index-rppi/",
    )),
    ("ddse_rppi", dict(
        publisher="Dubai Data and Statistics Establishment (DDSE, formerly Dubai Statistics Center), from DLD records",
        index_name="Residential Property Price Index",
        kind="price",
        dataset="Dubai Data portal: statistics table 878458285",
        base="2024 = 100",
        url="https://data.dubai/",
    )),
    ("ddse_rent", dict(
        publisher="Dubai Data and Statistics Establishment (DDSE), from Ejari",
        index_name="Residential Rent Price Index",
        kind="rent",
        dataset="Dubai Data portal: statistics table 250159075",
        base="2024 = 100",
        url="https://data.dubai/",
    )),
])

SLUG = {
    "all": "all", "flat": "flats", "villa": "villas",
    "General": "all", "Flats": "flats", "Villas": "villas", "Units": "units",
}


def write_if_changed(path, text):
    """Only rewrite a file when its bytes change (keeps synced folders free of conflict copies)."""
    data = text.encode("utf-8")
    if os.path.exists(path):
        with open(path, "rb") as f:
            if f.read() == data:
                return
    with open(path, "wb") as f:
        f.write(data)


def slug(label):
    if label in SLUG:
        return SLUG[label]
    s = label.lower().replace(" - ", "_").replace("-", "").replace(" ", "")
    return s.replace("primary", "primary").replace("offplan", "offplan")


def month_end(y, m):
    days = [31, 29 if (y % 4 == 0 and (y % 100 != 0 or y % 400 == 0)) else 28, 31, 30, 31, 30, 31, 31, 30, 31, 30, 31]
    return "%04d-%02d-%02d" % (y, m, days[m - 1])


def period_bounds(freq, period):
    if freq == "M":
        y, m = int(period[:4]), int(period[5:7])
        return "%s-01" % period, month_end(y, m)
    if freq == "Q":
        y, q = int(period[:4]), int(period[-1])
        return "%04d-%02d-01" % (y, 3 * q - 2), month_end(y, 3 * q)
    y = int(period)
    return "%04d-01-01" % y, "%04d-12-31" % y


def read_dld():
    rows = []
    with open(os.path.join(SRC, DLD_FILE), newline="", encoding="utf-8") as f:
        src = list(csv.DictReader(f))
    for line_no, r in enumerate(src, start=2):
        month = r["first_date_of_month"][:7]
        y, m = int(month[:4]), int(month[5:7])
        load = r["load_timestamp"][:10]
        for seg in ("all", "flat", "villa"):
            for freq, word in (("M", "monthly"), ("Q", "quarterly"), ("Y", "yearly")):
                if freq == "M":
                    period = month
                elif freq == "Q":
                    period = "%d-Q%d" % (y, (m + 2) // 3)
                else:
                    period = str(y)
                for measure, col in (("index", "%s_%s_index" % (seg, word)),
                                     ("index_price_aed", "%s_%s_price_index" % (seg, word))):
                    v = r[col].strip()
                    if v == "":
                        continue
                    rows.append(dict(
                        index_id="dld_mo_asher_sales", segment=SLUG[seg], segment_official={
                            "all": "villas & units", "flat": "units", "villa": "villa"}[seg],
                        frequency=freq, measure=measure, period=period, value=v,
                        base_period={"M": "2012-01", "Q": "2012-Q1", "Y": "2012"}[freq] if measure == "index" else "",
                        base_value="1" if measure == "index" else "",
                        unit="index" if measure == "index" else "AED",
                        source_file=DLD_FILE, source_locator="line %d, column %s" % (line_no, col),
                        source_load_date=load))
    return rows


def read_wide(fname, index_id, freq):
    rows = []
    with open(os.path.join(SRC, fname), newline="", encoding="utf-8") as f:
        lines = [l for l in f.read().splitlines()]
    header_line = next(i for i, l in enumerate(lines) if not l.startswith("#"))
    reader = list(csv.reader(lines[header_line:]))
    header = reader[0]
    for i, rec in enumerate(reader[1:], start=header_line + 2):
        label = rec[0]
        for col, v in zip(header[1:], rec[1:]):
            v = v.strip()
            if v == "":
                continue
            period = col if freq == "M" else "%s-Q%s" % (col[:4], col[-1])
            rows.append(dict(
                index_id=index_id, segment=slug(label), segment_official=label, frequency=freq,
                measure="index", period=period, value=v, base_period="2024", base_value="100", unit="index",
                source_file=fname, source_locator="line %d, column %s" % (i, col), source_load_date=""))
    return rows


def series_id(r):
    m = "" if r["measure"] == "index" else "_price"
    return "%s_%s_%s%s" % (r["index_id"], r["segment"], r["frequency"].lower(), m)


def main():
    rows = read_dld() + read_wide(PRICE_FILE, "ddse_rppi", "Q") + read_wide(RENT_FILE, "ddse_rent", "M")
    with open(os.path.join(SRC, RETRIEVED_FILE), encoding="utf-8") as f:
        retrieved = json.load(f)
    for r in rows:
        r["series_id"] = series_id(r)
        r["period_start"], r["period_end"] = period_bounds(r["frequency"], r["period"])
        meta = INDICES[r["index_id"]]
        r["publisher"] = meta["publisher"]
        r["index_name"] = meta["index_name"]
        r["kind"] = meta["kind"]
        r["retrieved_date"] = retrieved[r["source_file"]]
    rows.sort(key=lambda r: (list(INDICES).index(r["index_id"]), r["series_id"], r["period_start"]))

    os.makedirs(os.path.join(ROOT, "data"), exist_ok=True)
    os.makedirs(os.path.join(ROOT, "results"), exist_ok=True)
    cols = ["series_id", "index_id", "index_name", "publisher", "kind", "segment", "segment_official", "frequency",
            "measure", "period", "period_start", "period_end", "value", "unit", "base_period", "base_value",
            "source_file", "source_locator", "source_load_date", "retrieved_date"]
    with open(os.path.join(ROOT, "data", "indices_long.csv"), "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=cols, lineterminator="\n")
        w.writeheader()
        for r in rows:
            w.writerow({c: r[c] for c in cols})

    # one row per series
    series = OrderedDict()
    for r in rows:
        s = series.setdefault(r["series_id"], dict(r, n=0, first=r["period"], last=r["period"]))
        s["n"] += 1
        s["last"] = r["period"]
    scols = ["series_id", "index_id", "index_name", "publisher", "kind", "segment", "segment_official", "frequency",
             "measure", "unit", "base_period", "base_value", "first_period", "last_period", "observations"]
    with open(os.path.join(ROOT, "data", "series.csv"), "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(scols)
        for sid, s in series.items():
            w.writerow([sid, s["index_id"], s["index_name"], s["publisher"], s["kind"], s["segment"],
                        s["segment_official"], s["frequency"], s["measure"], s["unit"], s["base_period"],
                        s["base_value"], s["first"], s["last"], s["n"]])

    # rebased version: index series only, two common reference quarters
    by_series = OrderedDict()
    for r in rows:
        if r["measure"] == "index" and r["frequency"] in ("M", "Q"):
            by_series.setdefault(r["series_id"], []).append(r)

    def ref_value(obs, quarter):
        y, q = int(quarter[:4]), int(quarter[-1])
        if obs[0]["frequency"] == "Q":
            hit = [float(o["value"]) for o in obs if o["period"] == quarter]
            return hit[0] if hit else None
        months = ["%04d-%02d" % (y, 3 * q - 2 + k) for k in range(3)]
        hit = [float(o["value"]) for o in obs if o["period"] in months]
        return math.fsum(hit) / 3 if len(hit) == 3 else None

    rcols = ["series_id", "index_id", "segment", "frequency", "period", "period_start", "value_published",
             "rebased_2024q1", "rebased_2025q1"]
    with open(os.path.join(ROOT, "data", "indices_rebased.csv"), "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(rcols)
        for sid, obs in by_series.items():
            r24, r25 = ref_value(obs, "2024-Q1"), ref_value(obs, "2025-Q1")
            for o in obs:
                v = float(o["value"])
                w.writerow([sid, o["index_id"], o["segment"], o["frequency"], o["period"], o["period_start"],
                            o["value"], "%.2f" % (100 * v / r24) if r24 else "",
                            "%.2f" % (100 * v / r25) if r25 else ""])

    # the overlap: Q1 2020 to Q1 2024, the only stretch both price indices cover
    def q(sid, p):
        return float(next(o["value"] for o in by_series[sid] if o["period"] == p))

    with open(os.path.join(ROOT, "results", "overlap_2020q1_2024q1.csv"), "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(["segment", "dld_2020q1", "dld_2024q1", "dld_change_pct", "ddse_2020q1", "ddse_2024q1",
                    "ddse_change_pct", "gap_points"])
        for seg in ("all", "flats", "villas"):
            a0, a1 = q("dld_mo_asher_sales_%s_q" % seg, "2020-Q1"), q("dld_mo_asher_sales_%s_q" % seg, "2024-Q1")
            b0, b1 = q("ddse_rppi_%s_q" % seg, "2020-Q1"), q("ddse_rppi_%s_q" % seg, "2024-Q1")
            ca, cb = 100 * (a1 / a0 - 1), 100 * (b1 / b0 - 1)
            w.writerow([seg, a0, a1, "%.1f" % ca, b0, b1, "%.1f" % cb, "%.1f" % (ca - cb)])

    # data for the interactive chart (monthly and quarterly index series)
    chart = []
    for sid, obs in by_series.items():
        o0 = obs[0]
        chart.append(dict(id=sid, index=o0["index_id"], segment=o0["segment"], label=o0["segment_official"],
                          freq=o0["frequency"], kind=o0["kind"],
                          points=[[o["period_start"][:7], float(o["value"])] for o in obs]))
    os.makedirs(os.path.join(ROOT, "docs"), exist_ok=True)
    payload = json.dumps(dict(indices={k: dict(name=v["index_name"], publisher=v["publisher"], base=v["base"])
                                       for k, v in INDICES.items()}, series=chart), separators=(",", ":"))
    write_if_changed(os.path.join(ROOT, "docs", "data.js"), "window.INDICES = %s;\n" % payload)
    print("rows", len(rows), "series", len(series))


if __name__ == "__main__":
    main()
