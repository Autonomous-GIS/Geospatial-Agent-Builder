import os, textwrap
ws=os.environ['AGENT_WORKSPACE']
script=r'''#!/usr/bin/env python3
"""Global spatial autocorrelation of developed land share in Pinal County tracts.

Run: python analysis.py [optional input_dir] [optional output_dir]
Requires geopandas, rasterio, rasterio.features, libpysal, scipy, numpy, pandas.
"""
import os, sys
import numpy as np
import pandas as pd
import geopandas as gpd
import rasterio
from rasterio.windows import from_bounds
from rasterio.features import rasterize
from libpysal.weights import Queen, Rook
from scipy.sparse import csr_matrix
from scipy.spatial.distance import cdist

INPUT = sys.argv[1] if len(sys.argv) > 1 else os.environ.get("AGENT_DATA_DIR", "../input")
OUTPUT = sys.argv[2] if len(sys.argv) > 2 else os.environ.get("AGENT_WORKSPACE", ".")
TRACT_FILE = os.path.join(INPUT, "tracts_az.gpkg")
RASTER_FILE = os.path.join(INPUT, "landcover_az.tif")
PERMUTATIONS = 9999
SEED = 20250621
DEVELOPED_CODES = (21, 22, 23, 24)  # NLCD: developed open space through high intensity


def sym_binary_from_neighbors(neighbors, n):
    """Undirected union of a directed neighbor list, as sparse binary matrix."""
    edges = set()
    for i, js in neighbors.items():
        for j in js:
            i, j = int(i), int(j)
            if i != j:
                edges.add((i, j)); edges.add((j, i))
    if not edges:
        raise ValueError("Neighborhood graph has no links")
    ij = np.array(list(edges), dtype=int)
    return csr_matrix((np.ones(len(ij)), (ij[:, 0], ij[:, 1])), shape=(n, n))


def component_count(A):
    """Count connected components in an undirected adjacency matrix."""
    seen = set(); count = 0
    for start in range(A.shape[0]):
        if start in seen:
            continue
        count += 1; stack = [start]; seen.add(start)
        while stack:
            i = stack.pop()
            for j in A.indices[A.indptr[i]:A.indptr[i+1]]:
                if int(j) not in seen:
                    seen.add(int(j)); stack.append(int(j))
    return count


def moran_permutation(y, A, B=PERMUTATIONS, seed=SEED):
    """Row-standardized Moran I; one-sided conditional permutation test for positive I."""
    n = len(y)
    degree = np.asarray(A.sum(axis=1)).ravel()
    if np.any(degree == 0):
        raise ValueError("Unexpected island in neighborhood matrix")
    W = (csr_matrix(A) .multiply((1.0 / degree)[:, None])).tocsr()
    z = np.asarray(y, dtype=float) - np.mean(y)
    denom = np.dot(z, z)
    if denom <= 0:
        raise ValueError("No variation in developed shares")
    s0 = float(W.sum())
    factor = n / s0 / denom
    observed = float(factor * z.dot(W.dot(z)))
    rng = np.random.default_rng(seed)
    greater_equal = 0
    batch = 256
    for start in range(0, B, batch):
        m = min(batch, B - start)
        perm_idx = np.argsort(rng.random((m, n)), axis=1)
        zp = y[perm_idx].astype(float)
        zp -= zp.mean(axis=1, keepdims=True)
        wz = W.dot(zp.T).T
        vals = factor * np.einsum("ij,ij->i", zp, wz)
        greater_equal += int(np.count_nonzero(vals >= observed - 1e-14))
    p_upper = (greater_equal + 1) / (B + 1)
    return observed, -1.0 / (n - 1), p_upper


def main():
    os.makedirs(OUTPUT, exist_ok=True)
    tracts = gpd.read_file(TRACT_FILE)
    tracts = tracts[(tracts["STATEFP"].astype(str).str.zfill(2) == "04") &
                    (tracts["COUNTYFP"].astype(str).str.zfill(3) == "021")].copy()
    tracts = tracts.sort_values("GEOID").reset_index(drop=True)
    if tracts.empty:
        raise ValueError("No Pinal County census tracts found")
    with rasterio.open(RASTER_FILE) as src:
        tracts = tracts.to_crs(src.crs)
        win = from_bounds(*tracts.total_bounds, transform=src.transform).round_offsets().round_lengths()
        raster = src.read(1, window=win)
        transform = src.window_transform(win)
        labels = rasterize(((geom, i + 1) for i, geom in enumerate(tracts.geometry)),
                           out_shape=raster.shape, transform=transform,
                           fill=0, dtype="int32", all_touched=False)
        valid = (labels > 0) & (raster != src.nodata if src.nodata is not None else True)
        valid &= raster != 0  # supplied raster uses zero as its background/no-data code
        n = len(tracts)
        valid_pixels = np.bincount(labels[valid], minlength=n + 1)[1:]
        developed = np.bincount(labels[valid & np.isin(raster, DEVELOPED_CODES)], minlength=n + 1)[1:]
    if np.any(valid_pixels == 0):
        raise ValueError("At least one tract has no valid raster pixel centers")
    tracts["valid_pixels"] = valid_pixels
    tracts["developed_pixels"] = developed
    tracts["developed_share"] = developed / valid_pixels

    # Contiguity weights; explicit positional IDs preserve sorted tract order.
    queen_w = Queen.from_dataframe(tracts, use_index=False)
    rook_w = Rook.from_dataframe(tracts, use_index=False)
    matrices = {
        "queen_contiguity": sym_binary_from_neighbors(queen_w.neighbors, n),
        "rook_contiguity": sym_binary_from_neighbors(rook_w.neighbors, n),
    }
    # Centroid k-nearest links, symmetrized by union to obtain undirected neighborhoods.
    xy = np.column_stack([tracts.geometry.centroid.x, tracts.geometry.centroid.y])
    distances = cdist(xy, xy)
    np.fill_diagonal(distances, np.inf)
    for k in (4, 8):
        nearest = np.argsort(distances, axis=1)[:, :k]
        neighbors = {i: nearest[i].tolist() for i in range(n)}
        matrices[f"knn_{k}_centroids_union"] = sym_binary_from_neighbors(neighbors, n)

    rows = []
    for name, A in matrices.items():
        I, expected, p = moran_permutation(tracts["developed_share"].to_numpy(), A)
        links = int(A.nnz // 2)
        rows.append({
            "neighborhood": name,
            "tracts": n,
            "undirected_links": links,
            "connected_components": component_count(A),
            "moran_i": I,
            "null_expected_i": expected,
            "permutation_p_upper": p,
            "permutations": PERMUTATIONS,
            "seed": SEED,
            "developed_share_mean": float(tracts.developed_share.mean()),
            "developed_share_median": float(tracts.developed_share.median()),
            "raster_valid_pixels": int(valid_pixels.sum()),
            "raster_developed_pixels": int(developed.sum()),
        })
    out = os.path.join(OUTPUT, "results.csv")
    pd.DataFrame(rows).to_csv(out, index=False, float_format="%.10g")
    print(f"Wrote {out}; n={n}; share mean={tracts.developed_share.mean():.6f}; "
          f"median={tracts.developed_share.median():.6f}")
    for row in rows:
        print(f"{row['neighborhood']}: I={row['moran_i']:.6f}, "
              f"p_upper={row['permutation_p_upper']:.5g}, links={row['undirected_links']}")

if __name__ == "__main__":
    main()
'''
open(os.path.join(ws,'analysis.py'),'w').write(script)
print('wrote',os.path.join(ws,'analysis.py'))