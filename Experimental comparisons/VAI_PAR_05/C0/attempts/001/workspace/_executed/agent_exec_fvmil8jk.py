import os, textwrap
w=os.environ['AGENT_WORKSPACE']
script=r'''#!/usr/bin/env python3
"""Florida county hospital bed-rate sensitivity analysis.

Reads hospitals.csv and county_population.csv from AGENT_DATA_DIR and writes
results.csv to AGENT_WORKSPACE (or current directory if unset).
"""
from pathlib import Path
import os
import numpy as np
import pandas as pd

DATA = Path(os.environ.get("AGENT_DATA_DIR", "../input"))
OUT = Path(os.environ.get("AGENT_WORKSPACE", "."))
OUT.mkdir(parents=True, exist_ok=True)

hospitals = pd.read_csv(DATA / "hospitals.csv")
population = pd.read_csv(DATA / "county_population.csv")
fl = hospitals.loc[hospitals["state"].eq("FL")].copy()
fl["county_fips"] = pd.to_numeric(fl["county_fips"], errors="coerce").astype("Int64")
fl["beds"] = pd.to_numeric(fl["beds"], errors="coerce")
# Transparent single-value sensitivity assumption: Florida-wide median of
# reported beds among facilities of the same facility type.
type_medians = fl.groupby("type", dropna=False)["beds"].median()
fl["beds_type_median"] = fl["beds"].fillna(fl["type"].map(type_medians))
if fl.loc[fl["beds"].isna(), "beds_type_median"].isna().any():
    raise ValueError("Cannot impute missing beds: no observed Florida median for a type")

pop = population.loc[population["state_name"].eq("Florida"),
                     ["GEOID", "county_name", "population_2024"]].copy()
pop["GEOID"] = pd.to_numeric(pop["GEOID"], errors="raise").astype(int)
pop = pop.rename(columns={"GEOID": "county_fips", "county_name": "county",
                          "population_2024": "population_2024"})
if pop["county_fips"].duplicated().any() or (pop["population_2024"] <= 0).any():
    raise ValueError("Florida county population keys must be unique and positive")

out = pop.copy()
all_fac = fl.groupby("county_fips").size()
open_fac = fl.loc[fl.status.eq("OPEN")].groupby("county_fips").size()
closed_fac = fl.loc[fl.status.eq("CLOSED")].groupby("county_fips").size()
missing_all = fl.loc[fl.beds.isna()].groupby("county_fips").size()
missing_open = fl.loc[fl.status.eq("OPEN") & fl.beds.isna()].groupby("county_fips").size()
for name, series in [("listed_facilities", all_fac), ("open_facilities", open_fac),
                     ("closed_facilities", closed_fac),
                     ("facilities_missing_beds", missing_all),
                     ("open_facilities_missing_beds", missing_open)]:
    out[name] = out.county_fips.map(series).fillna(0).astype(int)

scenarios = {
    "open_known": (fl.status.eq("OPEN"), "beds"),
    "open_type_median": (fl.status.eq("OPEN"), "beds_type_median"),
    "all_status_known": (pd.Series(True, index=fl.index), "beds"),
    "all_status_type_median": (pd.Series(True, index=fl.index), "beds_type_median"),
}
rate_cols, rank_cols = [], []
for name, (status_mask, bed_col) in scenarios.items():
    # sum(min_count=1) preserves NaN for groups with no known bed counts;
    # after county merge those become zero contribution, not evidence of zero beds.
    beds = fl.loc[status_mask].groupby("county_fips")[bed_col].sum(min_count=1)
    bed_name, rate_name, rank_name = f"{name}_beds", f"{name}_per_1000", f"{name}_rank"
    out[bed_name] = out.county_fips.map(beds).fillna(0.0)
    out[rate_name] = out[bed_name] / out.population_2024 * 1000
    # 1 = highest rate; tied counties receive the minimum shared rank.
    out[rank_name] = out[rate_name].rank(method="min", ascending=False).astype(int)
    rate_cols.append(rate_name)
    rank_cols.append(rank_name)

out["rate_min_per_1000"] = out[rate_cols].min(axis=1)
out["rate_max_per_1000"] = out[rate_cols].max(axis=1)
out["rank_best"] = out[rank_cols].min(axis=1)
out["rank_worst"] = out[rank_cols].max(axis=1)
out["rank_spread"] = out["rank_worst"] - out["rank_best"]
out["county_fips"] = out["county_fips"].astype(str).str.zfill(5)
out = out.sort_values("county_fips")
out.to_csv(OUT / "results.csv", index=False, float_format="%.6f")

# Minimal reproducibility / completeness checks.
assert len(out) == 67 and out.county_fips.nunique() == 67
assert (out.population_2024 > 0).all()
assert len(fl) == 349 and fl.status.isin(["OPEN", "CLOSED"]).all()
assert int(fl.beds.isna().sum()) == 7
print(f"Wrote {OUT / 'results.csv'}: {len(out)} Florida counties; "
      f"{len(fl)} listed facilities, {int(fl.beds.isna().sum())} missing bed counts.")
'''
open(os.path.join(w,'analysis.py'),'w').write(script)
