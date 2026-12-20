import os, pathlib, textwrap
w=pathlib.Path(os.environ['AGENT_WORKSPACE']); print(w)
script=r'''#!/usr/bin/env python3
"""Pixel-derived developed-land shares and global Moran sensitivity for Pinal County.
Run: python analysis.py [--data-dir DIR] [--out-dir DIR] [--permutations B] [--seed S]
Inputs are read-only: tracts_az.gpkg and landcover_az.tif.
"""
import argparse, os
import numpy as np
import pandas as pd
import geopandas as gpd
import rasterio
from rasterio.features import rasterize
from rasterio.windows import from_bounds, bounds as window_bounds
from libpysal.weights import Queen, KNN
from scipy.sparse import csr_matrix

DEVELOPED = {21, 22, 23, 24}  # standard NLCD developed intensity classes
VALID = set(range(11, 96))     # classified land-cover codes; 0 is treated as NoData


def pixel_shares(data_dir):
    tracts = gpd.read_file(os.path.join(data_dir, 'tracts_az.gpkg'))
    tracts = tracts[(tracts['STATEFP'] == '04') & (tracts['COUNTYFP'] == '021')].copy()
    if tracts.empty or tracts['GEOID'].duplicated().any():
        raise ValueError('Expected unique Arizona Pinal County tract records')
    tracts = tracts.sort_values('GEOID').reset_index(drop=True)
    with rasterio.open(os.path.join(data_dir, 'landcover_az.tif')) as src:
        if src.crs is None:
            raise ValueError('Raster CRS missing')
        projected = tracts.to_crs(src.crs)
        # Crop to the county tract extent and assign each pixel by its center.
        win = from_bounds(*projected.total_bounds, transform=src.transform)
        win = win.round_offsets().round_lengths()
        win = win.intersection(rasterio.windows.Window(0, 0, src.width, src.height))
        arr = src.read(1, window=win)
        transform = src.window_transform(win)
        labels = rasterize(
            ((geom, i + 1) for i, geom in enumerate(projected.geometry)),
            out_shape=arr.shape, transform=transform, fill=0, all_touched=False,
            dtype='int32')
        valid_codes = np.isin(arr, list(VALID))
        developed_codes = np.isin(arr, list(DEVELOPED))
        counts = np.bincount(labels[valid_codes], minlength=len(tracts)+1)
        developed = np.bincount(labels[developed_codes], minlength=len(tracts)+1)
        tracts['valid_pixels'] = counts[1:]
        tracts['developed_pixels'] = developed[1:]
        if (tracts.valid_pixels == 0).any():
            raise ValueError('At least one tract has no classified raster pixel')
        tracts['developed_share'] = tracts.developed_pixels / tracts.valid_pixels
    return tracts


def global_moran(y, w, permutations, seed):
    """Row-standardized global Moran I with permutation null (two-sided about E[I])."""
    n = len(y)
    if w.n != n or list(w.id_order) != list(range(n)):
        raise ValueError('Weights order does not match sorted tract observations')
    w.transform = 'R'
    sparse = w.sparse.tocsr()
    z = np.asarray(y, dtype=float) - np.mean(y)
    den = float(z @ z)
    if den == 0:
        raise ValueError('No variation in developed shares')
    s0 = float(sparse.sum())
    obs = float(n / s0 * (z @ (sparse @ z)))
    expected = -1.0 / (n - 1)
    rng = np.random.default_rng(seed)
    sims = np.empty(permutations)
    for b in range(permutations):
        zp = rng.permutation(z)
        sims[b] = n / s0 * (zp @ (sparse @ zp))
    p = (1 + np.count_nonzero(np.abs(sims - expected) >= abs(obs - expected))) / (permutations + 1)
    return dict(n=n, moran_I=obs, expected_I=expected,
                permutation_sd=float(sims.std(ddof=1)), p_two_sided=float(p),
                perm_q025=float(np.quantile(sims, .025)),
                perm_q975=float(np.quantile(sims, .975)),
                n_permutations=permutations, seed=seed,
                min_neighbors=min(w.cardinalities.values()),
                max_neighbors=max(w.cardinalities.values()),
                islands=sum(v == 0 for v in w.cardinalities.values()),
                edges=int(sum(w.cardinalities.values()) / 2))


def run(data_dir, out_dir, permutations=9999, seed=202506):
    os.makedirs(out_dir, exist_ok=True)
    gdf = pixel_shares(data_dir)
    # Rebuild weights from the exact same sorted geometry rows and integer IDs.
    geoms = gdf.set_index('GEOID', drop=False).copy()
    queen_obj = Queen.from_dataframe(geoms, ids=list(range(len(geoms))))
    queen = queen_obj
    # Queen identifies shared-boundary neighbors; KNN provides a reasonable
    # non-contiguity alternative, especially across large/rural tract shapes.
    knn = KNN.from_dataframe(geoms, k=4, ids=list(range(len(geoms))))
    outputs = []
    for label, description, weights in [
        ('queen', 'Queen contiguity; row-standardized', queen),
        ('knn4', '4 nearest tract centroids; row-standardized', knn)]:
        stats = global_moran(gdf.developed_share.to_numpy(), weights, permutations, seed)
        stats.update(record_type='global_test', weight=label, neighborhood=description)
        outputs.append(stats)
    tractrows = gdf[['GEOID','NAME','developed_pixels','valid_pixels','developed_share']].copy()
    tractrows.insert(0, 'record_type', 'tract')
    # Unified long-form CSV: tract-level rates plus two global-test records.
    result = pd.concat([tractrows, pd.DataFrame(outputs)], ignore_index=True, sort=False)
    result.to_csv(os.path.join(out_dir, 'results.csv'), index=False, float_format='%.10g')
    return gdf, outputs

if __name__ == '__main__':
    ap = argparse.ArgumentParser()
    ap.add_argument('--data-dir', default=os.environ.get('AGENT_DATA_DIR', '../input'))
    ap.add_argument('--out-dir', default=os.environ.get('AGENT_WORKSPACE', '.'))
    ap.add_argument('--permutations', type=int, default=9999)
    ap.add_argument('--seed', type=int, default=202506)
    a = ap.parse_args()
    _, stats = run(a.data_dir, a.out_dir, a.permutations, a.seed)
    for s in stats:
        print({k:s[k] for k in ['weight','n','moran_I','expected_I','permutation_sd','p_two_sided','perm_q025','perm_q975','islands','edges']})
'''
(w/'analysis.py').write_text(script)
print('written',w/'analysis.py')