import os, textwrap
from pathlib import Path
ws=Path(os.environ['AGENT_WORKSPACE'])
script=r'''#!/usr/bin/env python3
"""Global spatial autocorrelation of developed-land shares in Pinal County, AZ.

Reads tracts_az.gpkg and landcover_az.tif from AGENT_DATA_DIR; writes
results.csv and skill_task_state.json to AGENT_WORKSPACE. No network access.
"""
from __future__ import annotations
import json, os
from pathlib import Path
import numpy as np
import pandas as pd
import geopandas as gpd
import rasterio
from rasterio.mask import mask
from libpysal.weights import Queen, Rook, KNN, W

PERMUTATIONS = 9999
SEED = 20250308
DEVELOPED_CODES = (21, 22, 23, 24)
OPEN_WATER_CODE = 11


def make_knn_union(gdf, ids, k=4):
    """Symmetric union of centroid k-nearest-neighbor links."""
    directed = KNN.from_dataframe(gdf, ids=ids, k=k, silence_warnings=True)
    neighbors = {i: set(directed.neighbors[i]) for i in ids}
    for i in ids:
        for j in tuple(neighbors[i]):
            neighbors[j].add(i)
    return W({i: sorted(neighbors[i]) for i in ids}, id_order=ids,
             silence_warnings=True)


def moran_permutation(x, w, rng, permutations=PERMUTATIONS):
    """Global Moran I and reproducible randomization-tail p-values."""
    n = len(x)
    w.transform = 'R'
    mat = w.sparse.tocsr()
    s0 = float(mat.sum())
    z = x - x.mean()
    denom = float(z @ z)
    observed = float((n / s0) * (z @ (mat @ z)) / denom)
    expected = -1.0 / (n - 1)
    # Each column is one random permutation; compute the same statistic as above.
    perm_ix = np.vstack([rng.permutation(n) for _ in range(permutations)]).T
    zp = x[perm_ix] - x.mean()
    sim = (n / s0) * np.sum(zp * (mat @ zp), axis=0) / denom
    p_right = (1 + int(np.count_nonzero(sim >= observed))) / (permutations + 1)
    p_two = (1 + int(np.count_nonzero(np.abs(sim - expected) >= abs(observed - expected)))) / (permutations + 1)
    return observed, expected, float(sim.mean()), p_right, p_two, float(sim.std(ddof=1))


def main():
    data_dir = Path(os.environ['AGENT_DATA_DIR'])
    out_dir = Path(os.environ['AGENT_WORKSPACE'])
    out_dir.mkdir(parents=True, exist_ok=True)
    gpkg = data_dir / 'tracts_az.gpkg'
    tif = data_dir / 'landcover_az.tif'
    if not gpkg.exists() or not tif.exists():
        raise FileNotFoundError('Expected tracts_az.gpkg and landcover_az.tif in AGENT_DATA_DIR')

    tracts = gpd.read_file(gpkg, layer='tracts')
    tracts = tracts.loc[(tracts['STATEFP'].astype(str).str.zfill(2) == '04') &
                        (tracts['COUNTYFP'].astype(str).str.zfill(3) == '021')].copy()
    tracts = tracts.sort_values('GEOID').reset_index(drop=True)
    if len(tracts) == 0 or tracts['GEOID'].duplicated().any():
        raise ValueError('Pinal tracts are absent or GEOID is not unique')
    if tracts.crs is None or not tracts.geometry.is_valid.all() or tracts.geometry.is_empty.any():
        raise ValueError('Missing CRS, invalid, or empty tract geometry')

    land_counts, developed_counts = [], []
    with rasterio.open(tif) as src:
        if src.crs is None or src.nodata is None:
            raise ValueError('Raster CRS/nodata metadata is required')
        tracts = tracts.to_crs(src.crs)
        if not np.allclose([abs(src.transform.a), abs(src.transform.e)], [30, 30], atol=1e-6):
            raise ValueError(f'Expected 30m land-cover pixels; got {src.res}')
        for geom in tracts.geometry:
            # Default center-based rasterization; boundary cells are not all_touched.
            a = mask(src, [geom], crop=True, filled=True, nodata=src.nodata,
                     all_touched=False)[0, :, :]
            valid_land = (a != src.nodata) & (a != OPEN_WATER_CODE)
            developed = np.isin(a, DEVELOPED_CODES)
            land_counts.append(int(valid_land.sum()))
            developed_counts.append(int(developed.sum()))
    land_counts = np.asarray(land_counts, dtype=np.int64)
    developed_counts = np.asarray(developed_counts, dtype=np.int64)
    if np.any(land_counts == 0) or np.any(developed_counts > land_counts):
        raise ValueError('Tract has no valid land pixels, or class counts are inconsistent')
    shares = developed_counts / land_counts
    if not np.isfinite(shares).all() or np.any((shares < 0) | (shares > 1)):
        raise ValueError('Invalid developed-land share')

    ids = tracts['GEOID'].astype(str).tolist()
    queen = Queen.from_dataframe(tracts, ids=ids, silence_warnings=True)
    rook = Rook.from_dataframe(tracts, ids=ids, silence_warnings=True)
    knn4 = make_knn_union(tracts, ids, k=4)
    definitions = [
        ('queen_contiguity', 'Queen polygon contiguity', queen),
        ('rook_contiguity', 'Rook polygon contiguity', rook),
        ('knn4_union', 'Symmetric union of 4-nearest tract-centroid links', knn4),
    ]
    rng = np.random.default_rng(SEED)
    rows = []
    for key, label, w in definitions:
        if w.id_order != ids:
            raise ValueError(f'Weights ID ordering mismatch for {key}')
        if any(i in w.neighbors[i] for i in ids):
            raise ValueError(f'Self-neighbor found for {key}')
        if any(len(w.neighbors[i]) == 0 for i in ids):
            raise ValueError(f'Isolated tract found for {key}')
        components, islands, links = w.n_components, len(w.islands), w.nonzero
        I, EI, simmean, p_right, p_two, sim_sd = moran_permutation(shares, w, rng)
        rows.append({
            'weights_id': key, 'weights_definition': label, 'n_tracts': len(shares),
            'developed_share_mean_unweighted': shares.mean(),
            'developed_share_median': np.median(shares), 'developed_share_sd': shares.std(ddof=1),
            'developed_share_min': shares.min(), 'developed_share_max': shares.max(),
            'moran_I': I, 'moran_expected_I': EI, 'permutation_mean_I': simmean,
            'permutation_sd_I': sim_sd, 'p_right_tail': p_right, 'p_two_sided': p_two,
            'permutations': PERMUTATIONS, 'random_seed': SEED,
            'weights_transform': 'row-standardized', 'directed_nonzero_links': links,
            'components': components, 'islands': islands,
        })
    results = pd.DataFrame(rows)
    results.to_csv(out_dir / 'results.csv', index=False, float_format='%.10g')

    state = {
      'objective': 'Test global spatial autocorrelation of tract-level developed-land shares in Pinal County, Arizona, and sensitivity to neighborhood definition.',
      'definitions': {
        'population': 'Pinal County census tracts selected from the supplied Arizona tract GeoPackage (STATEFP=04, COUNTYFP=021).',
        'outcome': 'Per-tract count of developed land-cover pixels (codes 21-24) divided by valid land pixels (all non-nodata classes except open water code 11); 30 m EPSG:5070 raster, pixel-center inclusion.',
        'statistic': 'Global Moran I; row-standardized weights; positive/right-tail randomization test and two-sided departure from null expectation -1/(n-1).',
      },
      'method': 'Zonal pixel proportions; global Moran I under Queen, Rook, and symmetric-union 4-nearest-centroid weights; 9,999 random permutations with fixed seed.',
      'inputs': [
        {'path': str(gpkg), 'units': 'tract polygons', 'provenance': 'provided local input; no vintage metadata verified'},
        {'path': str(tif), 'units': '30 m categorical land-cover raster, EPSG:5070', 'provenance': 'provided local input; raster year/product not specified in available metadata'},
      ],
      'verified_evidence': {'tracts_selected': int(len(shares)), 'all_tracts_have_land_pixels': bool(np.all(land_counts > 0)), 'land_pixel_count_min': int(land_counts.min()), 'land_pixel_count_max': int(land_counts.max()), 'output': str(out_dir / 'results.csv')},
      'completed_operations': ['filtered Pinal County tracts', 'reprojected polygons to raster CRS', 'computed land-cover class pixel shares', 'constructed and validated three weights graphs', 'calculated Moran I and permutation p-values', 'wrote results.csv'],
      'assumptions_and_limits': ['class codes 21-24 interpreted as developed and 11 as open water; raster has no recorded year/product metadata', 'global tract-level association is not local hotspot inference, causal evidence, population weighting, or evidence of temporal change'],
      'validation': {'unique_GEOID': True, 'geometries_valid': True, 'weights_aligned_to_GEOID_order': True, 'no_islands_or_self_links': True, 'shares_finite_and_in_unit_interval': True, 'permutations': PERMUTATIONS, 'seed': SEED},
      'next_action': 'Review results.csv and decision_note.md; no unresolved computational validation failures.'
    }
    (out_dir / 'skill_task_state.json').write_text(json.dumps(state, indent=2) + '\n')
    print(results[['weights_id','moran_I','moran_expected_I','p_right_tail','p_two_sided','components','islands']].to_string(index=False))

if __name__ == '__main__':
    main()
'''
(ws/'analysis.py').write_text(script)
print(ws/'analysis.py')