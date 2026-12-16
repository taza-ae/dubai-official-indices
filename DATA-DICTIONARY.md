# Data dictionary

All files are UTF-8 CSV with a header row and `.` as the decimal mark. Periods: months are `YYYY-MM`, quarters
`YYYY-Qn`, years `YYYY`. Every value in `value` is exactly as its publisher wrote it.

## `data/indices_long.csv`

One row is one published value of one series in one period.

| Column | Meaning |
|---|---|
| `series_id` | Short id of the series: index, part, frequency, and `_price` for DLD's AED index price. Listed in `data/series.csv` |
| `index_id` | `dld_mo_asher_sales`, `ddse_rppi` or `ddse_rent` |
| `index_name` | The index's official name |
| `publisher` | Who publishes it |
| `kind` | `price` or `rent` |
| `segment` | The part of the market, in a short form: `all`, `flats`, `villas`, `units`, `flats_primary_offplan`, `units_new`... |
| `segment_official` | The part as the publisher names it: `villas & units`, `Flats - Primary - Off-Plan`, `Units - Renew`... |
| `frequency` | `M` monthly, `Q` quarterly, `Y` yearly |
| `measure` | `index`, or `index_price_aed` for the AED figure DLD publishes beside Mo'asher |
| `period` | The period the value is for |
| `period_start`, `period_end` | First and last day of the period |
| `value` | The published value |
| `unit` | `index` or `AED` |
| `base_period`, `base_value` | The publisher's base: `2012-01` = 1 for monthly Mo'asher, `2012-Q1` = 1 quarterly, `2012` = 1 yearly; `2024` = 100 for both DDSE indices. Empty for AED values |
| `source_file` | The file in `sources/` the value was read from |
| `source_locator` | Line and column of that file, so any value can be found by hand |
| `source_load_date` | The load date the portal file carries (Mo'asher only) |
| `retrieved_date` | When the file was taken from the Dubai Data portal |

## `data/series.csv`

One row per series (40): the same descriptive columns as above, with `first_period`, `last_period` and
`observations`.

## `data/indices_rebased.csv`

The monthly and quarterly index series (not the AED prices, not the yearly Mo'asher), on two common reference
quarters.

| Column | Meaning |
|---|---|
| `series_id`, `index_id`, `segment`, `frequency`, `period`, `period_start` | As above |
| `value_published` | The published value |
| `rebased_2024q1` | `100 × value / value in Q1 2024`. For a monthly series the Q1 2024 value is the mean of January to March 2024. Joins the two price indices. Empty for the rent index, which starts in 2025 |
| `rebased_2025q1` | The same with Q1 2025. Joins the DDSE price and rent indices. Empty for Mo'asher, which ends in 2024 |

Rounded to two decimals. A rebased series keeps every percentage change of the published one.

## `data/crosscheck_dld_publications.csv`

Values printed in DLD's own news releases and index page, for comparison with the portal file.

| Column | Meaning |
|---|---|
| `series_id`, `period`, `measure` | Which published value it corresponds to |
| `value_in_publication` | The value as printed by DLD |
| `publication_title`, `publication_date`, `url` | Where it was printed |
| `note` | Anything odd, such as a wrong month in the release |

## `results/overlap_2020q1_2024q1.csv`

The change from Q1 2020 to Q1 2024 of both price indices, for all homes, flats and villas: the values at both ends,
the percentage change of each and the gap in percentage points.

## `sources/`

The three files as taken from the Dubai Data portal; see `SOURCES.md`.
