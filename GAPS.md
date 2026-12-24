# Gaps

What is missing or not yet checked, and what would close it.

| Gap | Why it matters | What would close it |
|---|---|---|
| **The DDSE values have one source, the portal's own tables.** They were read twice, on 24 November and on 23 December 2026, and every value was equal (see `SOURCES.md`). No other publication of the values was found | An error in the portal's table would not be caught | A DDSE release that prints some values |
| No published method found for the DDSE price index or the DDSE rent index | The reasons the two price indices differ cannot be fully explained; that the rent index behaves like a twelve-month average is our inference (`INDICES.md`, section 3) | The methodology note of each index, if DDSE publishes one |
| No release date for the DDSE tables | `source_load_date` is empty for them | The dataset page fields "last updated" on the portal (signed in) |
| Mo'asher in the open data ends in May 2024 | Nothing official from DLD after that in these files | A newer `residential_sale_index` file, or DLD's monthly reports after May 2024 |
| DLD's Mo'asher rental index is not in the open files we hold | The only official rent series here starts in 2025 | A rental index dataset from DLD, if the portal has one |
| Earlier editions of the DDSE price index on another base are not here | Old figures quoted in the press cannot be matched | Earlier DDSE tables or releases |
| Revisions of the DDSE indices | Two readings a month apart showed none; a publisher may still revise later | `scripts/fetch.py` prints every revised value at each new reading; they are logged in `CHANGELOG.md` |

## Downloads that would help (they need a signed-in portal session)

From the Dubai Data portal catalogue (`dsc` and `dld` entries):

- `dsc` / `residential_property_price_index`, for the "last updated" date of the DDSE price index.
- `dld` / `residential_sale_index`, a newer load, to see whether Mo'asher goes past May 2024.
- `dsc` / `commercial_property_price_index`: the official commercial counterpart.
- `dsc` / `consumer_price_index` and `dsc` / `inflation_rate`: to show home prices after inflation.
- `dsc` / `construction_cost_index_cci`: building costs beside home prices.
- `dsc` / `producer_price_index_ppi`, optional.

None of these was downloaded for this edition.
