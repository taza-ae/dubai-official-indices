<!--hf-->
<p align="center"><a href="https://github.com/taza-ae/dubai-official-indices"><img src="img/cover.png" alt="Dubai's official home price and rent indices in one table, with the base month you choose. By Taza." width="100%"></a></p>

[![DOI](https://zenodo.org/badge/DOI/{{DOI}}.svg)](https://doi.org/{{DOI}})
<!--/hf-->

# Dubai official home price and rent indices

Dubai's official indices of home prices and rents in one long table, each value traced to the cell of the official
file it came from: the Dubai Land Department's **Mo'asher** sales price index (base January 2012 = 1), and the Dubai
Data and Statistics Establishment's **Residential Property Price Index** and **Residential Rent Price Index**
(base 2024 = 100). With a copy rebased to a common quarter, the published methods and the reasons the two price
indices disagree. No index of Taza's own.

**[Interactive chart: pick the base month](https://taza-ae.github.io/dubai-official-indices/)** · [GitHub]({{GITHUB_URL}})
(method, checks, build scripts) · [Map of Dubai home prices and rents](https://taza.ae/) ·
[DOI {{DOI}}](https://doi.org/{{DOI}}) ·
<!--hf-->[Kaggle edition](https://www.kaggle.com/datasets/{{KAGGLE_ID}}/dubai-official-indices)<!--/hf--><!--kaggle-->[Hugging Face edition](https://huggingface.co/datasets/{{HF_ID}}/dubai-official-indices)<!--/kaggle-->

From Q1 2020 to Q1 2024 the two official price indices agree for all homes (+45.6% and +44.2%) and disagree for flats
(+49.3% and +34.2%). The reasons are set out in `INDICES.md`.

## This edition

Synced from GitHub release [{{REF}}]({{RELEASE_URL}}). Periods: Mo'asher monthly from
{{FIRST:data/indices_rebased.csv:period}}; the last period of every series is in `data/series.csv`. What changed in
each release is in `CHANGELOG.md`.

<!--hf-->
<p align="center"><img src="img/prices-light.svg" alt="Both official price indices on Q1 2020 = 100: all homes, flats and villas" width="100%"></p>
<!--/hf-->

## Files

| File | Rows | What a row is |
|---|---|---|
| `data/indices_long.csv` | {{ROWS:data/indices_long.csv}} | One published value: index, publisher, part, frequency, period, value, base and the source cell |
| `data/indices_rebased.csv` | {{ROWS:data/indices_rebased.csv}} | A monthly or quarterly index value, as published and on Q1 2024 = 100 and Q1 2025 = 100 |
| `data/series.csv` | {{ROWS:data/series.csv}} | One series with its first and last period |
| `data/crosscheck_dld_publications.csv` | {{ROWS:data/crosscheck_dld_publications.csv}} | A value printed in DLD's own releases, beside the open file |
| `results/overlap_2020q1_2024q1.csv` | {{ROWS:results/overlap_2020q1_2024q1.csv}} | Change of both price indices, Q1 2020 to Q1 2024 |

## Load it

<!--hf-->
```python
from datasets import load_dataset
d = load_dataset("{{HF_ID}}/dubai-official-indices", "indices_rebased", split="train").to_pandas()
d[d.series_id.isin(["dld_mo_asher_sales_flats_q", "ddse_rppi_flats_q"])].pivot(index="period", columns="series_id", values="rebased_2024q1")
```
<!--/hf-->
<!--kaggle-->
```python
import glob, pandas as pd
d = pd.read_csv(glob.glob("/kaggle/input/**/indices_rebased.csv", recursive=True)[0])
d[d.series_id.isin(["dld_mo_asher_sales_flats_q", "ddse_rppi_flats_q"])].pivot(index="period", columns="series_id", values="rebased_2024q1")
```

A starter notebook is in the **Code** tab.
<!--/kaggle-->

Compare percentage changes, or the rebased columns. Never compare levels on different bases (1.666 and 97.52 describe
the same quarter).

## Licence

- **The index values** are open data of the Dubai Land Department and the Dubai Data and Statistics Establishment,
  published on the [Dubai Data portal](https://data.dubai/), and are made available under the portal's **Open Data
  Licence** with no additional or different terms. Name the publishers and link to the original data where you can;
  do not suggest that your work is made or endorsed by them or the Dubai Government.
- **The text and charts** are Taza's work under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/); the
  scripts on GitHub are MIT. The cover, the name Taza and taza.ae are not covered; see https://taza.ae/terms/.
- The publishers have not reviewed or endorsed this dataset.

## How to credit

> {{CREDIT}}. Index values: Dubai Land Department (Mo'asher) and Dubai Data and Statistics Establishment.

Apps, websites, journalists and AI products that use these figures: please link to https://taza.ae. It is a request,
not a condition.

To cite: Taza, "Dubai official home price and rent indices in one table",
{{GITHUB_URL}}, doi:{{DOI}}.

```bibtex
@misc{taza_dubai_official_indices,
  author       = {{Taza}},
  title        = {Dubai official home price and rent indices in one table},
  year         = {2026},
  howpublished = {\url{https://github.com/taza-ae/dubai-official-indices}},
  doi          = {{{DOI}}},
  note         = {Source: Taza (https://taza.ae), dubai-official-indices}
}
```

## About Taza

Taza built the best map of Dubai property in the world: open, free, with an AI chat, on every sale and lease registered in Dubai. **[Open the map](https://taza.ae/)**

Nobody knows Dubai property better. We find the right home, buy it with you, handle payment, mortgage and visas, then furnish, let and manage it. Thousands of clients since 2019. **[What we do for you](https://taza.ae/about/)**

Corrections: [open an issue]({{GITHUB_URL}}/issues) or write to info@taza.ae.
