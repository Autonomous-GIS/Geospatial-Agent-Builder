import textwrap,os,pathlib
ws=pathlib.Path(os.environ['AGENT_WORKSPACE'])
script=r'''#!/usr/bin/env python3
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
for label, cls in [("Queen", Queen), ("Rook", Rook)]:
    w = cls.from_dataframe(g, ids="GEOID")
    assert list(w.id_order) == g.GEOID.tolist()
    assert w.n == len(y) and not w.islands
    components = len(set(w.component_labels))
    cardinalities = np.array(list(w.cardinalities.values()))
    w.transform = "r"  # each tract's neighbors contribute as an average
    W = w.sparse.tocsr()
    assert np.allclose(np.asarray(W.sum(axis=1)).ravel(), 1.0)
    z = y - y.mean()
    denom = float(z @ z)
    S0 = float(W.sum())
    I = float((len(y) / S0) * (z @ (W @ z)) / denom)
    # Independent API check under identical row-standardized weights.
    check = Moran(y, w, transformation="r", permutations=0).I
    assert np.isclose(I, check, atol=1e-12), (I, check)
    # Randomization null: shuffle tract rates over fixed locations; upper-tail
    # test is prespecified because question asks for positive clustering.
    rng = np.random.default_rng(SEED)
    idx = np.argsort(rng.random((P, len(y))), axis=1)
    zp = y[idx] - y.mean()
    numer = np.einsum("ij,ij->i", zp, (W @ zp.T).T)
    Ip = (len(y) / S0) * numer / denom
    exceed = int(np.count_nonzero(Ip >= I - 1e-14))
    p_upper = (exceed + 1) / (P + 1)
    rows.append({
        "weights": label, "variable": "below_poverty_est / poverty_universe_est",
        "n_tracts": len(y), "excluded_undefined_rate_tracts": len(county)-len(valid),
        "rate_min": float(y.min()), "rate_max": float(y.max()),
        "mean_tract_rate_unweighted": float(y.mean()),
        "weights_transform": "row-standardized", "neighbors_min": int(cardinalities.min()),
        "neighbors_mean": float(cardinalities.mean()), "neighbors_max": int(cardinalities.max()),
        "islands": len(w.islands), "components": components,
        "moran_I": I, "null_expected_I": float(-1/(len(y)-1)),
        "permutation_test": "randomization, upper-tail (positive association)",
        "permutations": P, "seed": SEED, "upper_tail_exceedances": exceed,
        "p_upper": p_upper, "esda_I_check": float(check)
    })

out = pd.DataFrame(rows)
out.to_csv(OUT / "results.csv", index=False, float_format="%.10g")
print(out[["weights", "n_tracts", "moran_I", "null_expected_I", "upper_tail_exceedances", "p_upper", "neighbors_min", "neighbors_mean", "neighbors_max", "components"]].to_string(index=False))
'''
(ws/'analysis.py').write_text(script)
print(ws/'analysis.py')