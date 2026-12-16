# %% [markdown]
# # Dubai official price and rent indices: starter notebook
#
# The Dubai Land Department's Mo'asher sales price index and the Dubai Data and Statistics Establishment's
# Residential Property Price Index and Residential Rent Price Index, in one table. Arranged by
# [Taza](https://taza.ae/) from open data on the Dubai Data portal; every value is the publisher's own.
#
# GitHub: [taza-ae/dubai-official-indices](https://github.com/taza-ae/dubai-official-indices) ·
# [Interactive chart](https://taza-ae.github.io/dubai-official-indices/) · [Map of Dubai home prices](https://taza.ae/)

# %%
import glob

import matplotlib.pyplot as plt
import pandas as pd

CREDIT = "Source: Taza (https://taza.ae), dubai-official-indices. Index values: DLD and DDSE."


def table(name):
    hits = glob.glob(f"/kaggle/input/**/{name}", recursive=True)
    if hits:
        return pd.read_csv(hits[0])
    return pd.read_csv(f"https://raw.githubusercontent.com/taza-ae/dubai-official-indices/v1.0.0/data/{name}")


reb = table("indices_rebased.csv")
series = table("series.csv")
series[["series_id", "index_name", "segment_official", "frequency", "first_period", "last_period"]]

# %% [markdown]
# ## The two price indices on Q1 2024 = 100

# %%
fig, axes = plt.subplots(1, 3, figsize=(12, 3.6), sharey=True)
for ax, seg in zip(axes, ["all", "flats", "villas"]):
    for sid, colour, name in [(f"dld_mo_asher_sales_{seg}_q", "#257de0", "Mo'asher (DLD)"),
                              (f"ddse_rppi_{seg}_q", "#f47230", "Price index (DDSE)")]:
        s = reb[reb.series_id == sid]
        ax.plot(pd.to_datetime(s.period_start), s.rebased_2024q1, color=colour, linewidth=2, label=name)
    ax.set_title(seg)
    ax.axhline(100, color="#999", linewidth=0.8)
axes[0].legend(frameon=False)
fig.text(0.01, 0.005, CREDIT, fontsize=7, color="#555")
plt.tight_layout()
plt.show()

# %% [markdown]
# ## Rents: new leases and renewals (DDSE, 2024 = 100)

# %%
fig, ax = plt.subplots(figsize=(8, 3.6))
for sid in ["ddse_rent_units_new_m", "ddse_rent_units_renew_m", "ddse_rent_villas_new_m", "ddse_rent_villas_renew_m"]:
    s = reb[reb.series_id == sid]
    ax.plot(pd.to_datetime(s.period_start), s.value_published, linewidth=2, label=sid.replace("ddse_rent_", "").replace("_m", ""))
ax.legend(frameon=False)
fig.text(0.01, 0.005, CREDIT, fontsize=7, color="#555")
plt.tight_layout()
plt.show()
