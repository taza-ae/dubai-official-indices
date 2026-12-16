# Sources

Three files, taken from the Dubai Data portal (https://data.dubai/) on 24 November 2026 while signed in to the portal.
They are kept unchanged in `sources/`, so every value in `data/` can be traced to a cell.

| File in `sources/` | Dataset on the portal | Publisher | Notes |
|---|---|---|---|
| `residential_sale_index_2026-11-01_18-18-19_0001.csv` | `residential_sale_index` ("Residential Properties Sale Index", theme Property Price Index) | Dubai Land Department | The portal's download, decompressed. Each row carries the load time 2026-11-01 18:17:43. 159 months, March 2011 to May 2024. Quarterly values sit on the last month of a quarter, yearly ones on December |
| `residential_price_index_base2024.csv` | statistics table 878458285, Residential Property Price Index, base 2024 = 100 | Dubai Data and Statistics Establishment, from DLD | The portal gives statistics tables as JSON. This CSV was written from that JSON on the day of download, one row per part and one column per quarter; its first line names the table |
| `residential_rent_index_base2024.csv` | statistics table 250159075, Residential Rent Price Index, base 2024 = 100, from Ejari | Dubai Data and Statistics Establishment | As above, one column per month |

SHA-256 of the files as committed:

```
755e16cfa4eed504ad6eb77825226e395e5b62b60b2db03b46deca7aff6b2939  residential_sale_index_2026-11-01_18-18-19_0001.csv
97539dc02101733b00b7b822352c8a2726e9103ade645d2ce1b23c1ab716315c  residential_price_index_base2024.csv
9c4ca1e7bb15c609d55082f588d9cc34306a47fddaa57cc73341f13bc04f52d3  residential_rent_index_base2024.csv
```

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
