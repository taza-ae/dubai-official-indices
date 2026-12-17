# Gaps

What is missing or not yet checked, and what would close it.

| Gap | Why it matters | What would close it |
|---|---|---|
| **The DDSE values come from one copy, with no second source.** The two DDSE tables were copied once from the portal's JSON answer and checked then only by the number of points. No second publication of their values was found on pages open without signing in | A copying slip would not be caught | A fresh download of tables 878458285 and 250159075 (needs a signed-in portal session), compared cell by cell with `sources/`; or a DDSE release that prints some values |
| No published method found for the DDSE price index or the DDSE rent index | The reasons the two price indices differ cannot be fully explained | The methodology note of each index, if DDSE publishes one |
| No release date for the DDSE tables | `source_load_date` is empty for them | The dataset page fields "last updated" on the portal (signed in) |
| Mo'asher in the open data ends in May 2024 | Nothing official from DLD after that in these files | A newer `residential_sale_index` file, or DLD's monthly reports after May 2024 |
| DLD's Mo'asher rental index is not in the open files we hold | The only official rent series here starts in 2025 | A rental index dataset from DLD, if the portal has one |
| Earlier editions of the DDSE price index on another base are not here | Old figures quoted in the press cannot be matched | Earlier DDSE tables or releases |
| Revisions of the DDSE indices | Only one copy exists so far | Compare each new copy with the last and log the changes in `CHANGELOG.md` |

## Downloads that would help (need the owner's portal sign-in)

From the Dubai Data portal catalogue (`dsc` and `dld` entries):

- `dsc` / `residential_property_price_index` and the DDSE statistics tables 878458285 (price) and 250159075 (rent),
  again, for the cell-by-cell check and the "last updated" date.
- `dld` / `residential_sale_index`, a newer load, to see whether Mo'asher goes past May 2024.
- `dsc` / `commercial_property_price_index`: the official commercial counterpart.
- `dsc` / `consumer_price_index` and `dsc` / `inflation_rate`: to show home prices after inflation.
- `dsc` / `construction_cost_index_cci`: building costs beside home prices.
- `dsc` / `producer_price_index_ppi`, optional.

None of these was downloaded for this edition.
