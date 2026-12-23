# Sources

Three files from the Dubai Data portal (https://data.dubai/), kept unchanged in `sources/`, so every value in `data/`
can be traced to a cell. The day each file was last read from the portal is in `sources/retrieved.json` and in the
`retrieved_date` column of the data.

| File in `sources/` | Dataset on the portal | Publisher | Notes |
|---|---|---|---|
| `residential_sale_index_2026-11-01_18-18-19_0001.csv` | `residential_sale_index` ("Residential Properties Sale Index", theme Property Price Index) | Dubai Land Department | The portal's download, decompressed. Each row carries the load time 2026-11-01 18:17:43. 159 months, March 2011 to May 2024. Quarterly values sit on the last month of a quarter, yearly ones on December |
| `residential_price_index_base2024.csv` | statistics table 878458285, Residential Property Price Index, base 2024 = 100 | Dubai Data and Statistics Establishment, from DLD | The portal gives statistics tables as JSON. This CSV was written from that JSON on the day of download, one row per part and one column per quarter; its first line names the table |
| `residential_rent_index_base2024.csv` | statistics table 250159075, Residential Rent Price Index, base 2024 = 100, from Ejari | Dubai Data and Statistics Establishment | As above, one column per month |

## Reading the two DDSE tables again

The portal serves its statistics tables as JSON to anyone, without signing in:
`https://data.dubai/o/dda/data-services/dataset-metadata?datasetId=<id>&download=true` with the ids above.
[`scripts/fetch.py`](scripts/fetch.py) reads both tables and rewrites the two CSV files in the same layout, values
exactly as published:

```
python scripts/fetch.py --check    # says what would change, writes nothing
python scripts/fetch.py            # rewrites the files that changed and notes the day in sources/retrieved.json
python scripts/build.py && python scripts/charts.py && python tests/verify.py
```

It prints every earlier value that the publisher revised, and refuses a table that lost a period or a part. The portal
answers from addresses in the UAE; from a data centre abroad its firewall may refuse the request, and the script then
stops without writing. The DLD file is a signed-in download and is not fetched by the script.

**Second reading, 23 December 2026.** Both tables were read again with the script and compared cell by cell with the
first copy of 24 November 2026: all 352 published values were equal, none revised.

## Other publications used

- Dubai Land Department, *Dubai House Price Index, Methodology 2020* (Mo'asher):
  https://dubailand.gov.ae/media/qnslugbi/the-dubai-house-price-index-methodology.pdf (read 17 December 2026).
- DLD index page and news releases of 8 June 2020, 7 September 2020 and 26 April 2022, listed with their values in
  `data/crosscheck_dld_publications.csv` (read 17 December 2026).
- Bank for International Settlements, residential property prices, series `M.AE.4.1.0.2.1.0` (Dubai), for the note
  that it comes from REIDIN, a private compiler (read 17 December 2026). No BIS or REIDIN values are copied here.

## How the files were checked

`tests/verify.py` reads `sources/` on its own and checks that:

1. every value in `data/indices_long.csv` equals the cell its `source_locator` names, for the right period and part;
2. every non-empty index cell of the three source files appears in `data/` exactly once;
3. every rebased value and the overlap table follow from the published values;
4. the 32 values printed in DLD's releases match the portal file (index values exactly, AED index prices within AED 1).

It runs on every push in GitHub Actions.
