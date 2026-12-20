import os, textwrap
ws=os.environ['AGENT_WORKSPACE']
script=r'''#!/usr/bin/env python3
"""Test global spatial clustering of Centre County tract poverty-rate estimates.

Reads read-only inputs from AGENT_DATA_DIR and writes results.csv to
AGENT_WORKSPACE. Uses row-standardized queen contiguity and a one-sided
permutation test of positive global Moran's I.
"""
from pathlib import Path
import os
import numpy as np
import pandas as pd
import geopandas as gpd
from libpysal.weights import Queen
from libpysal.weights.spatial_lag import lag_spatial
from esda.moran import Moran

N_PERMUTATIONS = 99_999
SEED = 24_681_357


def main():
    data_dir = Path(os.environ["AGENT_DATA_DIR"])
    out_dir = Path(os.environ["AGENT_WORKSPACE"])
    out_dir.mkdir(parents=True, exist_ok=True)

    acs = pd.read_csv(data_dir / "acs_pa.csv", dtype={"GEOID": str})
    geoms = gpd.read_file(data_dir / "tracts_pa.gpkg")
    acs["GEOID"] = acs["GEOID"].astype(str).str.zfill(11)
    geoms["GEOID"] = geoms["GEOID"].astype(str).str.zfill(11)

    county = acs.loc[acs["state"].eq(42) & acs["county"].eq(27)].copy()
    if county["GEOID"].duplicated().any():
        raise ValueError("Duplicate Centre County GEOIDs in estimates")
    county = county.merge(
        geoms[["GEOID", "geometry"]], on="GEOID", how="left", validate="one_to_one"
    )
    if county.geometry.isna().any():
        raise ValueError("Missing tract geometry for one or more Centre County records")

    county["poverty_rate"] = np.where(
        county["poverty_universe_est"] > 0,
        county["below_poverty_est"] / county["poverty_universe_est"],
        np.nan,
    )
    valid = county.loc[np.isfinite(county["poverty_rate"])].copy().reset_index(drop=True)
    if len(valid) < 2:
        raise ValueError("Insufficient valid tract rates")

    # Queen contiguity: tracts sharing any boundary point are neighbors.
    weights = Queen.from_dataframe(valid, use_index=False)
    if weights.islands:
        raise ValueError(f"Isolated tracts under queen contiguity: {weights.islands}")
    weights.transform = "R"
    values = valid["poverty_rate"].to_numpy(dtype=float)

    # Moran's permutation generator uses NumPy's legacy global random state.
    np.random.seed(SEED)
    test = Moran(values, weights, transformation="r", permutations=N_PERMUTATIONS)
    # Prespecified upper-tail test: H1 is positive spatial autocorrelation.
    p_upper = (np.count_nonzero(test.sim >= test.I) + 1) / (len(test.sim) + 1)
    sim_mean = float(np.mean(test.sim))
    sim_sd = float(np.std(test.sim, ddof=0))
    z_sim = (float(test.I) - sim_mean) / sim_sd if sim_sd else np.nan
    lag = lag_spatial(weights, values)

    tract_out = county[[
        "GEOID", "NAME", "poverty_universe_est", "below_poverty_est", "poverty_rate", "geometry"
    ]].copy().set_index("GEOID")
    tract_out["analysis_included"] = tract_out["poverty_rate"].notna()
    tract_out["exclusion_reason"] = np.where(
        tract_out["analysis_included"], "", "poverty_universe_est is zero or rate unavailable"
    )
    tract_out["queen_neighbor_count"] = np.nan
    tract_out["queen_neighbor_mean_rate"] = np.nan
    for i, row in valid.iterrows():
        geoid = row["GEOID"]
        tract_out.loc[geoid, "queen_neighbor_count"] = len(weights.neighbors[i])
        tract_out.loc[geoid, "queen_neighbor_mean_rate"] = lag[i]

    # Overall inference is repeated per tract to keep this a single, usable CSV
    # while retaining both tract-level rates/lags and the test result.
    tract_out["poverty_rate_pct"] = tract_out["poverty_rate"] * 100
    tract_out["queen_neighbor_mean_rate_pct"] = tract_out["queen_neighbor_mean_rate"] * 100
    tract_out["global_morans_I"] = float(test.I)
    tract_out["expected_I_randomization"] = float(test.EI)
    tract_out["permutation_null_mean"] = sim_mean
    tract_out["permutation_null_sd"] = sim_sd
    tract_out["permutation_z"] = z_sim
    tract_out["p_one_sided_permutation"] = p_upper
    tract_out["permutations"] = len(test.sim)
    tract_out["random_seed"] = SEED
    tract_out["valid_tracts"] = len(valid)
    tract_out["queen_components"] = weights.n_components
    tract_out = tract_out.reset_index().drop(columns="geometry")
    tract_out.to_csv(out_dir / "results.csv", index=False, float_format="%.10g")

    print(f"Wrote {out_dir / 'results.csv'}; n={len(valid)}, I={test.I:.6f}, "
          f"one-sided permutation p={p_upper:.6g}")


if __name__ == "__main__":
    main()
'''
open(ws+'/analysis.py','w').write(script)
print(ws+'/analysis.py')