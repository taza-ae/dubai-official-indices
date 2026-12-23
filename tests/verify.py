"""Check every published value against the official source files, cell by cell.

Run from the repository root:  python tests/verify.py
Written apart from scripts/build.py on purpose: it reads sources/ again in its own way and fails loudly.
Standard library only. Exit code 0 means every check passed.
"""
import csv
import json
import io
import math
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FAIL = []


def check(cond, msg):
    if not cond:
        FAIL.append(msg)


def load_source(name):
    """Return {(line_number, column_name): cell} for a source file, comment lines included in the count."""
    with open(os.path.join(ROOT, "sources", name), encoding="utf-8") as f:
        text = f.read()
    lines = text.splitlines()
    cells = {}
    start = 0
    while lines[start].startswith("#"):
        start += 1
    rows = list(csv.reader(io.StringIO("\n".join(lines[start:]))))
    header = rows[0]
    first_col = header[0]
    for k, rec in enumerate(rows[1:]):
        line_no = start + 2 + k
        for col, v in zip(header, rec):
            cells[(line_no, col)] = v.strip()
    return cells, header, first_col


def main():
    with open(os.path.join(ROOT, "data", "indices_long.csv"), newline="", encoding="utf-8") as f:
        longrows = list(csv.DictReader(f))
    sources = {}
    used = set()

    # 1. every published value is the source cell it points to
    for r in longrows:
        name = r["source_file"]
        if name not in sources:
            sources[name] = load_source(name)
        cells = sources[name][0]
        loc = r["source_locator"]
        line_no = int(loc.split(",")[0].split()[1])
        col = loc.split("column ")[1]
        key = (line_no, col)
        check(key in cells, "no such cell %s %s" % (name, loc))
        if key not in cells:
            continue
        check((name, key) not in used, "cell used twice: %s %s" % (name, loc))
        used.add((name, key))
        check(abs(float(cells[key]) - float(r["value"])) < 1e-9,
              "value differs: %s %s source=%s published=%s" % (name, loc, cells[key], r["value"]))
        # the period must match the cell's own row and column
        if name.startswith("residential_sale_index"):
            month = cells[(line_no, "first_date_of_month")][:7]
            y, m = int(month[:4]), int(month[5:7])
            want = {"M": month, "Q": "%d-Q%d" % (y, (m + 2) // 3), "Y": str(y)}[r["frequency"]]
            check(r["period"] == want, "period differs: %s %s" % (loc, r["period"]))
        else:
            want = col if r["frequency"] == "M" else "%s-Q%s" % (col[:4], col[-1])
            check(r["period"] == want, "period differs: %s %s" % (loc, r["period"]))
            label = cells[(line_no, sources[name][2])]
            check(r["segment_official"] == label, "label differs: %s %s" % (loc, label))

    # 2. every index value in the sources is published once
    for name, (cells, header, first_col) in sources.items():
        for (line_no, col), v in cells.items():
            if v == "" or col in (first_col, "first_date_of_month", "load_timestamp"):
                continue
            check((name, (line_no, col)) in used, "source cell not published: %s line %d %s" % (name, line_no, col))
    with open(os.path.join(ROOT, "sources", "retrieved.json"), encoding="utf-8") as f:
        retrieved = json.load(f)
    for name in os.listdir(os.path.join(ROOT, "sources")):
        check(name in sources or name == "retrieved.json", "source file not used: %s" % name)
    check(sorted(retrieved) == sorted(sources), "retrieved.json does not name the source files")
    for r in longrows:
        check(r["retrieved_date"] == retrieved.get(r["source_file"]),
              "retrieved_date differs from retrieved.json: %s %s" % (r["series_id"], r["period"]))

    # 3. the rebased file follows from the published values
    values = {(r["series_id"], r["period"]): float(r["value"]) for r in longrows}
    with open(os.path.join(ROOT, "data", "indices_rebased.csv"), newline="", encoding="utf-8") as f:
        reb = list(csv.DictReader(f))

    def ref(sid, freq, y, q):
        if freq == "Q":
            return values.get((sid, "%d-Q%d" % (y, q)))
        ms = [values.get((sid, "%04d-%02d" % (y, 3 * q - 2 + k))) for k in range(3)]
        return math.fsum(ms) / 3 if None not in ms else None

    for r in reb:
        v = values[(r["series_id"], r["period"])]
        check(abs(v - float(r["value_published"])) < 1e-9, "rebased file copies a wrong value: %s" % r)
        for colname, (y, q) in (("rebased_2024q1", (2024, 1)), ("rebased_2025q1", (2025, 1))):
            base = ref(r["series_id"], r["frequency"], y, q)
            if base is None:
                check(r[colname] == "", "rebased value without a reference quarter: %s" % r)
            else:
                check(abs(round(100 * v / base, 2) - float(r[colname])) < 0.0051, "rebased value wrong: %s" % r)

    # 4. the headline comparison follows from the published values
    with open(os.path.join(ROOT, "results", "overlap_2020q1_2024q1.csv"), newline="", encoding="utf-8") as f:
        for r in csv.DictReader(f):
            seg = r["segment"]
            a = 100 * (values[("dld_mo_asher_sales_%s_q" % seg, "2024-Q1")] /
                       values[("dld_mo_asher_sales_%s_q" % seg, "2020-Q1")] - 1)
            b = 100 * (values[("ddse_rppi_%s_q" % seg, "2024-Q1")] / values[("ddse_rppi_%s_q" % seg, "2020-Q1")] - 1)
            check("%.1f" % a == r["dld_change_pct"] and "%.1f" % b == r["ddse_change_pct"], "overlap wrong: %s" % seg)

    # 5. DLD's own publications: index values equal, AED index prices within AED 1 (rounding)
    with open(os.path.join(ROOT, "data", "crosscheck_dld_publications.csv"), newline="", encoding="utf-8") as f:
        cc = list(csv.DictReader(f))
    near = 0
    for r in cc:
        v = values.get((r["series_id"], r["period"]))
        check(v is not None, "cross-check point missing: %s %s" % (r["series_id"], r["period"]))
        if v is None:
            continue
        diff = abs(v - float(r["value_in_publication"]))
        tol = 1.0 if r["measure"] == "index_price_aed" else 1e-9
        check(diff <= tol, "differs from DLD publication: %s %s %s vs %s" % (r["series_id"], r["period"], v,
                                                                            r["value_in_publication"]))
        near += diff > 1e-9

    print("published values checked against source cells: %d" % len(longrows))
    print("DLD publication points: %d (%d within AED 1, the rest exact)" % (len(cc), near))
    if FAIL:
        print("FAILED: %d" % len(FAIL))
        for m in FAIL[:30]:
            print(" -", m)
        sys.exit(1)
    print("all checks passed")


if __name__ == "__main__":
    main()
