# Changelog

## v1.1.1

No change in the data.

- `INDICES.md`: how to read the rent index. It moves much like an average of the last twelve months. This is our
  inference from rebuilding it from the open rent contracts; the publisher does not state it where we looked.

## v1.1.0

New periods from the publisher, read from the portal on 23 December 2026:

- DDSE Residential Property Price Index: Q3 2026 added (all homes 108.45, after 109.50 in Q2).
- DDSE Residential Rent Price Index: November 2026 added (all homes 115.62, after 115.67 in October).
- No earlier value was revised. `data/indices_long.csv` now holds 1,712 values in 40 series.
- The charts follow the last period in the data; the facts, the README and `INDICES.md` are brought up to it.

Tools:

- `scripts/fetch.py` reads the two DDSE tables from the portal again and rewrites their copies in `sources/`. The
  portal serves them without signing in, which `GAPS.md` had wrong.
- Second reading on 23 December 2026: all 352 values of the first copy were equal, none revised.
- The day each source file was read is kept in `sources/retrieved.json`; `retrieved_date` follows it and
  `tests/verify.py` checks it.

## v1.0.2

- First release archived on Zenodo, with a DOI. No change in the data.

## v1.0.1

No change to the data. Kaggle edition: tags that Kaggle accepts ("time series" was refused).

## v1.0.0

First edition.

- Three official indices in one long table, 1,690 values in 40 series: DLD's Mo'asher sales price index (monthly,
  quarterly and yearly, March 2011 to May 2024, with DLD's AED index price), the DDSE Residential Property Price Index
  (quarterly, Q1 2020 to Q2 2026) and the DDSE Residential Rent Price Index (monthly, January 2025 to October 2026).
- A rebased copy on Q1 2024 = 100 and on Q1 2025 = 100.
- The comparison of the two price indices over Q1 2020 to Q1 2024.
- 32 values from DLD's own 2020–2022 releases, compared with the portal file.
- An interactive chart where the reader picks the base month, and two SVG charts.
- Sources: Dubai Data portal files retrieved on 24 November 2026.
