#!/usr/bin/env python3
"""Global Moran test of Centre County tract poverty rates.
Reads acs_pa.csv and tracts_pa.gpkg from AGENT_DATA_DIR; writes results.csv to AGENT_WORKSPACE.
"""
from pathlib import Path
import os
import numpy as np
import pandas as pd
import geopandas as gpd
from libpysal.weights import Queen, Rook
from esda import Moran

DATA = Path(os.environ["AGENT_DATA_DIR"])
OUT = Path(os.environ["AGENT_WORKSPACE"])
P = 99_999
SEED = 20250308
COUNTY_PREFIX = "42027"  # Pennsylvania, Centre County

acs = pd.read_csv(DATA / "acs_pa.csv", dtype={"GEOID": str})
tracts = gpd.read_file(DATA / "tracts_pa.gpkg")
tracts["GEOID"] = tracts["GEOID"].astype(str)
assert acs.GEOID.notna().all() and acs.GEOID.is_unique
assert tracts.GEOID.notna().all() and tracts.GEOID.is_unique
county = acs.loc[acs.GEOID.str.startswith(COUNTY_PREFIX)].copy()
assert len(county) > 0
county["poverty_rate"] = county["below_poverty_est"] / county["poverty_universe_est"].where(county["poverty_universe_est"] > 0)
# The one 0/0 tract has no defined rate; exclude it and rebuild weights below.
valid = county.loc[county.poverty_rate.notna()].copy()
assert np.isfinite(valid.poverty_rate).all() and len(valid) == 40
assert (valid.below_poverty_est >= 0).all() and (valid.poverty_universe_est > 0).all()
g = tracts.loc[tracts.GEOID.isin(valid.GEOID)].merge(
    valid[["GEOID", "poverty_rate"]], on="GEOID", validate="one_to_one"
).sort_values("GEOID").reset_index(drop=True)
assert len(g) == len(valid) and g.GEOID.tolist() == valid.sort_values("GEOID").GEOID.tolist()
assert g.crs is not None and g.geometry.is_valid.all()
y = g.set_index("GEOID").loc[g.GEOID, "poverty_rate"].to_numpy(float)
assert np.isfinite(y).all() and np.var(y) > 0

rows = []
scenarios = [("all_defined_rates", valid)]
# This denominator screen is a diagnostic, not the primary sample or a claim
# that 100 is a universal reliability threshold.
scenarios.append(("denominator_ge_100_diagnostic", county.loc[county.poverty_universe_est >= 100].copy()))
for scenario, sample in scenarios:
    sg = tracts.loc[tracts.GEOID.isin(sample.GEOID)].merge(
        sample[["GEOID", "poverty_rate"]], on="GEOID", validate="one_to_one"
    ).sort_values("GEOID").reset_index(drop=True)
    sy = sg["poverty_rate"].to_numpy(dtype=float)
    assert len(sy) == len(sample) and np.isfinite(sy).all()
    for label, cls in [("Queen", Queen), ("Rook", Rook)]:
        w = cls.from_dataframe(sg, ids="GEOID")
        assert list(w.id_order) == sg.GEOID.tolist()
        assert w.n == len(sy) and not w.islands
        components = len(set(w.component_labels))
        cardinalities = np.array(list(w.cardinalities.values()))
        w.transform = "r"
        W = w.sparse.tocsr()
        assert np.allclose(np.asarray(W.sum(axis=1)).ravel(), 1.0)
        z = sy - sy.mean()
        denom = float(z @ z)
        S0 = float(W.sum())
        I = float((len(sy) / S0) * (z @ (W @ z)) / denom)
        check = Moran(sy, w, transformation="r", permutations=0).I
        assert np.isclose(I, check, atol=1e-12), (I, check)
        # Randomization null: shuffle rates across fixed tract locations.
        # Upper tail tests the prespecified positive-association alternative.
        rng = np.random.default_rng(SEED)
        idx = np.argsort(rng.random((P, len(sy))), axis=1)
        zp = sy[idx] - sy.mean()
        numer = np.einsum("ij,ij->i", zp, (W @ zp.T).T)
        Ip = (len(sy) / S0) * numer / denom
        exceed = int(np.count_nonzero(Ip >= I - 1e-14))
        p_upper = (exceed + 1) / (P + 1)
        rows.append({
            "sample_scenario": scenario, "weights": label,
            "variable": "below_poverty_est / poverty_universe_est",
            "denominator_filter": "positive denominator" if scenario == "all_defined_rates" else "poverty_universe_est >= 100 (diagnostic only)",
            "n_tracts": len(sy),
            "excluded_undefined_rate_tracts": len(county)-len(valid),
            "excluded_for_diagnostic_filter": len(valid)-len(sample) if scenario != "all_defined_rates" else 0,
            "rate_min": float(sy.min()), "rate_max": float(sy.max()),
            "mean_tract_rate_unweighted": float(sy.mean()),
            "weights_transform": "row-standardized",
            "neighbors_min": int(cardinalities.min()),
            "neighbors_mean": float(cardinalities.mean()),
            "neighbors_max": int(cardinalities.max()),
            "islands": len(w.islands), "components": components,
            "moran_I": I, "null_expected_I": float(-1/(len(sy)-1)),
            "permutation_test": "randomization, upper-tail (positive association)",
            "permutations": P, "seed": SEED,
            "upper_tail_exceedances": exceed, "p_upper": p_upper,
            "esda_I_check": float(check)
        })

out = pd.DataFrame(rows)
out.to_csv(OUT / "results.csv", index=False, float_format="%.10g")
print(out[["sample_scenario", "weights", "n_tracts", "moran_I", "null_expected_I", "upper_tail_exceedances", "p_upper", "neighbors_min", "neighbors_mean", "neighbors_max", "components"]].to_string(index=False))
