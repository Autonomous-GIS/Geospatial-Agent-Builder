import os, textwrap
ws=os.environ['AGENT_WORKSPACE']
script=r'''#!/usr/bin/env python3
"""Global Moran test for estimated poverty rates in Centre County, PA."""
from pathlib import Path
import os
import numpy as np
import pandas as pd
import geopandas as gpd
from libpysal.weights import Queen

DATA = Path(os.environ["AGENT_DATA_DIR"])
OUT = Path(os.environ["AGENT_WORKSPACE"])
PERMUTATIONS = 9_999
SEED = 20250308
COUNTY_GEOID_PREFIX = "42027"  # Pennsylvania (42), Centre County (027)

# Read the full supplied layers, then select Centre County by the tract GEOID.
acs = pd.read_csv(DATA / "acs_pa.csv", dtype={"GEOID": str})
tracts = gpd.read_file(DATA / "tracts_pa.gpkg", layer="tracts")
if not acs.GEOID.is_unique or acs.GEOID.isna().any():
    raise ValueError("ACS GEOID values must be unique and non-null")
if not tracts.GEOID.is_unique or tracts.GEOID.isna().any():
    raise ValueError("Tract GEOID values must be unique and non-null")

county = tracts.loc[tracts.GEOID.str.startswith(COUNTY_GEOID_PREFIX)].copy()
if county.empty:
    raise ValueError("No Centre County tract polygons found")
if (~county.geometry.is_valid).any():
    raise ValueError("Invalid Centre County geometries found")
joined = county.merge(acs, on="GEOID", how="left", validate="one_to_one", suffixes=("_geo", "_acs"))
if joined["poverty_universe_est"].isna().any() or joined["below_poverty_est"].isna().any():
    raise ValueError("County tract(s) lack poverty estimates after GEOID join")
if (joined["poverty_universe_est"] < 0).any() or (joined["below_poverty_est"] < 0).any():
    raise ValueError("Negative poverty counts are not valid")

joined["poverty_rate"] = joined["below_poverty_est"] / joined["poverty_universe_est"].where(joined["poverty_universe_est"] > 0)
valid = np.isfinite(joined["poverty_rate"].to_numpy())
excluded = joined.loc[~valid, "GEOID"].astype(str).tolist()
sample = joined.loc[valid].copy().set_index("GEOID", drop=False)
if len(sample) < 3:
    raise ValueError("Too few valid tracts")

# Queen contiguity: shared edge or vertex; row-standardized so neighbors
# contribute as their mean. Data are aligned explicitly to the weights' IDs.
w = Queen.from_dataframe(sample, use_index=True)
if w.islands or w.n_components != 1:
    raise ValueError(f"Queen graph has islands/components: {w.islands}, {w.n_components}")
w.transform = "r"
y = sample.loc[w.id_order, "poverty_rate"].to_numpy(dtype=float)
n = len(y)
if w.n != n or not np.isfinite(y).all():
    raise ValueError("Weight/data alignment or finite-value check failed")

# Global Moran's I and a directional randomization test. Permute the observed
# tract rates among fixed locations; p is the upper-tail Monte Carlo p-value
# with the +1 correction, for the pre-specified alternative I > its null value.
z = y - y.mean()
denom = float(z @ z)
W = w.sparse.tocsr()
s0 = float(W.sum())
if denom <= 0 or s0 <= 0:
    raise ValueError("Moran statistic undefined")
observed = float((n / s0) * (z @ (W @ z)) / denom)
null_expectation = -1.0 / (n - 1)
rng = np.random.default_rng(SEED)
simulated = np.empty(PERMUTATIONS, dtype=float)
for i in range(PERMUTATIONS):
    zp = rng.permutation(z)
    simulated[i] = (n / s0) * (zp @ (W @ zp)) / denom
exceedances = int(np.count_nonzero(simulated >= observed))
p_upper = (exceedances + 1) / (PERMUTATIONS + 1)

# Invariants / independently available topology summary for auditability.
results = pd.DataFrame([{
    "geography": "Centre County, Pennsylvania census tracts",
    "source_files": "acs_pa.csv; tracts_pa.gpkg",
    "tracts_in_county": int(len(joined)),
    "tracts_analyzed": int(n),
    "excluded_zero_or_invalid_denominator_tracts": int(len(excluded)),
    "excluded_geoid": ";".join(excluded),
    "rate_definition": "below_poverty_est / poverty_universe_est",
    "mean_tract_rate": float(y.mean()),
    "median_tract_rate": float(np.median(y)),
    "weights": "Queen contiguity (edge or vertex), row-standardized",
    "islands": int(len(w.islands)),
    "connected_components": int(w.n_components),
    "global_moran_I": observed,
    "moran_null_expectation": null_expectation,
    "permutation_null_mean": float(simulated.mean()),
    "permutation_null_sd": float(simulated.std(ddof=1)),
    "permutations": PERMUTATIONS,
    "random_seed": SEED,
    "test_alternative": "positive spatial autocorrelation (upper tail)",
    "upper_tail_exceedances": exceedances,
    "monte_carlo_p_upper_plus1": p_upper,
    "alpha": 0.05,
    "conclusion_at_0_05": "evidence of positive clustering" if observed > 0 and p_upper < 0.05 else "insufficient evidence of positive clustering",
}])
OUT.mkdir(parents=True, exist_ok=True)
results.to_csv(OUT / "results.csv", index=False)
print(results.to_string(index=False))
'''
open(os.path.join(ws,'analysis.py'),'w').write(script)
print(os.path.join(ws,'analysis.py'))