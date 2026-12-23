"""Read the two DDSE index tables from the Dubai Data portal and rewrite their copies in sources/.

Run from the repository root:  python scripts/fetch.py [--check]

The portal serves its statistics tables as JSON, without sign-in:
  https://data.dubai/o/dda/data-services/dataset-metadata?datasetId=<id>&download=true
  878458285  Residential Property Price Index, base 2024 = 100 (quarterly)
  250159075  Residential Rent Price Index, base 2024 = 100, from Ejari (monthly)
Each table is written as one row per part and one column per period, values exactly as published.
A file is rewritten only when the table changed; the day is then noted in sources/retrieved.json. A table that lost a period, a part or most of its values is
refused: the old file stays and the run fails, so a broken answer from the portal never reaches data/.
The DLD file (Mo'asher) is a portal download that needs a sign-in; it ends in May 2024 and is not fetched here.
--check prints what would change and writes nothing. Standard library only.
"""
import csv
import io
import json
import os
import sys
import time
import urllib.request
from datetime import datetime, timezone

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = os.path.join(ROOT, "sources")
URL = "https://data.dubai/o/dda/data-services/dataset-metadata?datasetId=%s&download=true"
UA = "Mozilla/5.0 (compatible; dubai-official-indices; +https://github.com/taza-ae/dubai-official-indices)"

TABLES = [
    dict(id="878458285", file="residential_price_index_base2024.csv",
         first_line="# Data.Dubai 878458285 Residential Property Price Index, base 2024=100; DDSE/DLD",
         part="Resdential Properties",       # the portal's own spelling of the column
         rename={"General Index": "General"}),
    dict(id="250159075", file="residential_rent_index_base2024.csv",
         first_line="# Data.Dubai 250159075 Residential Rent Price Index, base 2024=100, from Ejari; DDSE",
         part="Type",
         rename={"RRPI General Index": "General"}),
]


def get(table_id):
    last = None
    for attempt in range(4):
        try:
            req = urllib.request.Request(URL % table_id, headers={"User-Agent": UA, "Accept": "application/json"})
            with urllib.request.urlopen(req, timeout=60) as r:
                answer = json.loads(r.read().decode("utf-8"))
            if answer.get("success") and answer.get("data"):
                return answer["data"]
            last = "no data in the answer: %s" % str(answer)[:200]
        except Exception as e:  # the portal answers slowly at times
            last = repr(e)
        time.sleep(15 * (attempt + 1))
    raise SystemExit("table %s could not be read: %s" % (table_id, last))


def period_of(row):
    if "Period" in row:                                   # "2026/Q2"
        y, q = row["Period"].split("/")
        return "%sQ%s" % (y, q[-1])
    return "%04d-%02d" % (int(row["Year"]), int(row["Month_Number"]))


def text_of(value):
    """The value as published: the portal sends prices as text ("109.50") and rents as numbers (115.67)."""
    if value is None:
        return ""
    if isinstance(value, str):
        return value.strip()
    return repr(float(value)) if float(value) != int(value) else str(int(value))


def to_wide(table, rows):
    parts, periods, cell = [], set(), {}
    for r in sorted(rows, key=lambda r: (period_of(r), r["sort_id"])):
        label = table["rename"].get(r[table["part"]], r[table["part"]])
        if label not in parts:
            parts.append(label)
        p = period_of(r)
        periods.add(p)
        if (label, p) in cell and cell[(label, p)] != text_of(r["Value"]):
            raise SystemExit("%s: two values for %s %s" % (table["file"], label, p))
        cell[(label, p)] = text_of(r["Value"])
    periods = sorted(periods)
    out = io.StringIO()
    out.write(table["first_line"] + "\n")
    w = csv.writer(out, lineterminator="\n")
    w.writerow(["type"] + periods)
    for label in parts:
        w.writerow([label] + [cell.get((label, p), "") for p in periods])
    return out.getvalue(), parts, periods, cell


def read_wide(text):
    lines = [l for l in text.splitlines() if not l.startswith("#")]
    rows = list(csv.reader(lines))
    header = rows[0]
    return {(r[0], p): v for r in rows[1:] for p, v in zip(header[1:], r[1:])}, [r[0] for r in rows[1:]], header[1:]


def main():
    check = "--check" in sys.argv
    changed = False
    for table in TABLES:
        path = os.path.join(SRC, table["file"])
        new_text, parts, periods, cell = to_wide(table, get(table["id"]))
        with open(path, encoding="utf-8") as f:
            old_text = f.read()
        old_cell, old_parts, old_periods = read_wide(old_text)
        if new_text == old_text:
            print("%s: no change (through %s)" % (table["file"], periods[-1]))
            continue
        lost_periods = [p for p in old_periods if p not in periods]
        lost_parts = [p for p in old_parts if p not in parts]
        emptied = [k for k, v in old_cell.items() if v != "" and cell.get(k, "") == ""]
        if lost_periods or lost_parts or emptied:
            raise SystemExit("%s: the portal's table lost data (periods %s, parts %s, %d values); nothing written"
                             % (table["file"], lost_periods, lost_parts, len(emptied)))
        revised = sorted(k for k, v in old_cell.items() if v != "" and float(cell[k]) != float(v))
        added = [p for p in periods if p not in old_periods]
        print("%s: new periods %s; %d earlier values revised" % (table["file"], added or "none", len(revised)))
        for label, p in revised:
            print("  revised %s %s: %s -> %s" % (label, p, old_cell[(label, p)], cell[(label, p)]))
        changed = True
        if not check:
            with open(path, "w", encoding="utf-8", newline="") as f:
                f.write(new_text)
            note = os.path.join(SRC, "retrieved.json")
            with open(note, encoding="utf-8") as f:
                days = json.load(f)
            days[table["file"]] = datetime.now(timezone.utc).strftime("%Y-%m-%d")
            with open(note, "w", encoding="utf-8") as f:
                f.write(json.dumps(days, indent=2) + "\n")
    print("changed" if changed else "unchanged")


if __name__ == "__main__":
    main()
