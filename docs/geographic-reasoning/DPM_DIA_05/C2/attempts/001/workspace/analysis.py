#!/usr/bin/env python3
"""Reproducible geometry/boundary QA for supplied King County road extract.

Reads only supplied roads_wa.gpkg and counties.geojson (AGENT_DATA_DIR),
selects county_geoid 53033, preserves source line geometry/attributes, and writes
roads_reviewed.gpkg plus row-level audit.csv to AGENT_WORKSPACE. Lengths are
planar in EPSG:2926 (US survey feet); county-overlay metrics are diagnostics,
not geometry edits or a network construction.
"""
from pathlib import Path
from collections import Counter, defaultdict
import hashlib, os
import geopandas as gpd
import numpy as np
import pandas as pd
import shapely

DATA = Path(os.environ.get('AGENT_DATA_DIR', 'input'))
OUT = Path(os.environ.get('AGENT_WORKSPACE', '.'))
OUT.mkdir(parents=True, exist_ok=True)
COUNTY = '53033'
MEASURE_CRS = 'EPSG:2926'  # NAD83 / Washington South, US survey feet

roads = gpd.read_file(DATA / 'roads_wa.gpkg', layer='roads')
if roads.crs is None:
    raise ValueError('Road layer has no CRS; refusing to measure.')
# source_row is zero-based row order in the supplied source layer; no FID rewrite.
king = roads.loc[roads['county_geoid'].astype(str) == COUNTY].copy()
king.insert(0, 'source_row', king.index.astype('int64'))
king.reset_index(drop=True, inplace=True)
if king.empty:
    raise ValueError(f'No roads have county_geoid={COUNTY}')

counties = gpd.read_file(DATA / 'counties.geojson')
match = counties.loc[counties['GEOID'].astype(str) == COUNTY]
if len(match) != 1:
    raise ValueError(f'Expected one county polygon for {COUNTY}, found {len(match)}')
county_geom = match.geometry.iloc[0]
if not county_geom.is_valid:
    raise ValueError('County boundary is invalid; do not use for overlay without review.')

# Geometry checks and lengths in a local projected CRS. Input/output geometries
# remain in source CRS and are never repaired, snapped, merged, or clipped.
proj = king.to_crs(MEASURE_CRS)
g = proj.geometry.array
if any(x is None or x.is_empty for x in king.geometry.array):
    raise ValueError('Null/empty road geometry requires individual handling.')
poly = gpd.GeoSeries([county_geom], crs=counties.crs).to_crs(MEASURE_CRS).iloc[0]
if not poly.is_valid:
    raise ValueError('Projected county boundary is invalid.')
length_ft = shapely.length(g)
inside_geom = shapely.intersection(g, poly)
outside_geom = shapely.difference(g, poly)
inside_ft = shapely.length(inside_geom)
outside_ft = shapely.length(outside_geom)
intersects = shapely.intersects(g, poly)
covered = shapely.covered_by(g, poly)

# Exact geometric-equality groups, orientation-insensitive via GEOS normalize.
# Hashes are keys only; group equality is verified using normalized WKB bytes.
norm_wkb = [shapely.normalize(x).wkb for x in king.geometry.array]
geom_groups = defaultdict(list)
for i, b in enumerate(norm_wkb):
    geom_groups[b].append(i)
geom_group_key = [''] * len(king)
geom_group_n = np.ones(len(king), dtype='int64')
for b, ix in geom_groups.items():
    digest = hashlib.sha256(b).hexdigest()
    for i in ix:
        geom_group_key[i] = digest
        geom_group_n[i] = len(ix)
raw_wkb = [x.wkb for x in king.geometry.array]
raw_hash = [hashlib.sha256(b).hexdigest() for b in raw_wkb]
raw_counts = Counter(raw_wkb)
raw_n = np.array([raw_counts[b] for b in raw_wkb], dtype='int64')

# LINEARID repetition in the King selection and in the full supplied layer.
king_id_n = king.groupby('LINEARID', dropna=False)['source_row'].transform('size').to_numpy()
all_id_n_map = roads.groupby('LINEARID', dropna=False).size().to_dict()
all_county_n_map = roads.groupby('LINEARID', dropna=False)['county_geoid'].nunique().to_dict()
state_id_n = king['LINEARID'].map(all_id_n_map).to_numpy(dtype='int64')
state_county_n = king['LINEARID'].map(all_county_n_map).to_numpy(dtype='int64')

# Exact endpoint co-location is a geometry observation only: it is NOT a graph
# edge/junction assertion, since grade, access and routing semantics are absent.
endpoint_coords = []
for geom in king.geometry.array:
    coords = list(geom.coords) if geom.geom_type == 'LineString' else []
    endpoint_coords.append((tuple(coords[0]), tuple(coords[-1])) if coords else (None, None))
endpoint_freq = Counter(c for pair in endpoint_coords for c in pair if c is not None)
shared_end_n = np.array([sum(endpoint_freq[c] > 1 for c in pair if c is not None)
                         for pair in endpoint_coords], dtype='int64')

# Boundary proximity uses projected endpoint-to-boundary distance; never snap.
boundary = poly.boundary
end_pts = []
for geom in proj.geometry.array:
    cs = list(geom.coords) if geom.geom_type == 'LineString' else []
    end_pts.append((shapely.Point(cs[0]), shapely.Point(cs[-1])) if cs else (None, None))
end_boundary_ft = np.array([
    [shapely.distance(p, boundary) if p is not None else np.nan for p in pair]
    for pair in end_pts
], dtype=float)
near1_n = np.sum(end_boundary_ft <= 1.0, axis=1).astype('int64')
near10_n = np.sum(end_boundary_ft <= 10.0, axis=1).astype('int64')
relation = np.where(covered, 'covered_by_county',
                    np.where(intersects, 'partly_outside_or_boundary_touch', 'disjoint_from_county'))

# Add clearly named QA/measurement fields; preserve all original fields.
king['length_ft_2926'] = length_ft
# EPSG:2926 uses US survey feet; convert with exact US survey foot definition.
king['length_m'] = length_ft * (1200.0 / 3937.0)
king['county_inside_ft'] = inside_ft
king['county_outside_ft'] = outside_ft
king['county_relation'] = relation
king['linearid_n_king'] = king_id_n.astype('int64')
king['linearid_n_source'] = state_id_n
king['linearid_counties_source'] = state_county_n
king['equal_geom_sha256'] = geom_group_key
king['equal_geom_n'] = geom_group_n
king['raw_wkb_sha256'] = raw_hash
king['raw_wkb_n'] = raw_n
king['shared_endpoint_n'] = shared_end_n
king['endpoints_within_1ft_boundary'] = near1_n
king['endpoints_within_10ft_boundary'] = near10_n

# Row-level audit omits geometry but retains source attributes and every QA field.
audit_cols = ['source_row', 'LINEARID', 'FULLNAME', 'RTTYP', 'MTFCC', 'state_code',
              'county_geoid', 'length_ft_2926', 'length_m', 'county_inside_ft',
              'county_outside_ft', 'county_relation', 'linearid_n_king',
              'linearid_n_source', 'linearid_counties_source', 'equal_geom_sha256',
              'equal_geom_n', 'raw_wkb_sha256', 'raw_wkb_n', 'shared_endpoint_n',
              'endpoints_within_1ft_boundary', 'endpoints_within_10ft_boundary']
king[audit_cols].to_csv(OUT / 'audit.csv', index=False, float_format='%.6f')
# Store original input CRS geometries, not the projected measuring copy.
out_gpkg = OUT / 'roads_reviewed.gpkg'
if out_gpkg.exists():
    out_gpkg.unlink()
king.to_file(out_gpkg, layer='roads_reviewed', driver='GPKG', index=False)

# Short reproducibility summary on stdout for independent checks.
print(f'rows={len(king)}; crs={king.crs}; invalid={(~king.geometry.is_valid).sum()}')
print(f'length_ft={length_ft.sum():.3f}; inside_ft={inside_ft.sum():.3f}; outside_ft={outside_ft.sum():.3f}')
print(f'equal_geometry_groups={sum(len(ix)>1 for ix in geom_groups.values())}; '
      f'equal_geometry_excess={sum(len(ix)-1 for ix in geom_groups.values())}')
print(f'linearid_repeated_king={(king_id_n>1).sum()}; '
      f'king_rows_with_id_elsewhere={(state_id_n>1).sum()}')
print(f'covered={(covered).sum()}; intersects={intersects.sum()}; disjoint={(~intersects).sum()}')
print(f'wrote {out_gpkg} and {OUT / "audit.csv"}')
