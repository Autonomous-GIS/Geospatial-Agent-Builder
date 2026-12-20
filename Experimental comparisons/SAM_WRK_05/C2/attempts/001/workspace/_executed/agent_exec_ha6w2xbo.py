from pathlib import Path
import os
w=Path(os.environ['AGENT_WORKSPACE'])
script=r'''#!/usr/bin/env python3
"""Screen Pinal County tracts for high poverty and distance from recorded open AZ hospitals.

Inputs are the three assigned local files. Distances are planar centroid-to-point
straight-line distances (EPSG:26912), not road travel times. Components are polygon
contiguity groups, not statistically significant local spatial clusters.
"""
import argparse, os
from pathlib import Path
import numpy as np
import pandas as pd
import geopandas as gpd
from scipy.spatial import cKDTree


def connected_components(frame, indices, projected, rook=False):
    """Return connected components for selected row indices; queen or rook contiguity."""
    indices = list(indices)
    adjacency = {i: [] for i in indices}
    for n, i in enumerate(indices):
        gi = projected.loc[i].geometry
        for j in indices[n + 1:]:
            gj = projected.loc[j].geometry
            if gi.touches(gj):
                if not rook or gi.boundary.intersection(gj.boundary).length > 1.0:
                    adjacency[i].append(j)
                    adjacency[j].append(i)
    result, seen = [], set()
    for i in indices:
        if i in seen:
            continue
        stack, group = [i], []
        seen.add(i)
        while stack:
            node = stack.pop()
            group.append(node)
            for neighbor in adjacency[node]:
                if neighbor not in seen:
                    seen.add(neighbor)
                    stack.append(neighbor)
        result.append(group)
    return result, adjacency


def main(data_dir, out_dir):
    data_dir, out_dir = Path(data_dir), Path(out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    tracts = gpd.read_file(data_dir / 'tracts_az.gpkg')
    acs = pd.read_csv(data_dir / 'acs_az.csv', dtype={'GEOID': str})
    hospitals = pd.read_csv(data_dir / 'hospitals.csv')
    if not tracts.GEOID.is_unique or not acs.GEOID.is_unique:
        raise ValueError('Tract/ACS GEOID keys must be unique (prevent join duplication).')
    p = tracts.loc[tracts.COUNTYFP.astype(str).str.zfill(3).eq('021')].copy()
    p = p.merge(acs, on='GEOID', how='left', validate='one_to_one', suffixes=('_shape', '_acs'))
    p['total_population_est'] = pd.to_numeric(p.total_population_est, errors='coerce')
    p['poverty_universe_est'] = pd.to_numeric(p.poverty_universe_est, errors='coerce')
    p['below_poverty_est'] = pd.to_numeric(p.below_poverty_est, errors='coerce')
    valid_rate = (p.poverty_universe_est > 0) & p.below_poverty_est.notna()
    p['poverty_rate'] = np.where(valid_rate, p.below_poverty_est / p.poverty_universe_est, np.nan)
    if p.empty or p.GEOID.isna().any() or p.total_population_est.isna().any() or p.poverty_rate.isna().any():
        raise ValueError('Pinal tract/ACS join or poverty data incomplete; inspect before interpreting.')

    # Arizona facilities only, but do not clip facilities to the county boundary.
    open_az = hospitals.loc[
        hospitals.status.astype(str).str.upper().eq('OPEN') &
        hospitals.state.astype(str).str.upper().eq('AZ') &
        hospitals.latitude.notna() & hospitals.longitude.notna()
    ].copy()
    if open_az.empty:
        raise ValueError('No valid Arizona OPEN hospital points; inventory unavailable.')
    fac = gpd.GeoDataFrame(open_az, geometry=gpd.points_from_xy(open_az.longitude, open_az.latitude), crs='EPSG:4326').to_crs('EPSG:26912')
    metric = p.to_crs('EPSG:26912')
    centroids = metric.geometry.centroid
    tree = cKDTree(np.column_stack([fac.geometry.x.to_numpy(), fac.geometry.y.to_numpy()]))
    distances_m, facility_idx = tree.query(np.column_stack([centroids.x.to_numpy(), centroids.y.to_numpy()]))
    p['nearest_open_km'] = distances_m / 1000.0
    near = fac.iloc[facility_idx].reset_index(drop=True)
    p['nearest_hospital_id'] = near.hospital_id.astype(str).to_numpy()
    p['nearest_hospital_type'] = near.type.astype(str).to_numpy()
    p['nearest_hospital_county'] = near.county.astype(str).to_numpy()
    p['centroid_lat'] = centroids.y.to_numpy()  # projected y, overwritten below with lon/lat coords
    cent_lonlat = gpd.GeoSeries(centroids, crs='EPSG:26912').to_crs('EPSG:4326')
    p['centroid_lon'] = cent_lonlat.x.to_numpy()
    p['centroid_lat'] = cent_lonlat.y.to_numpy()

    poverty_cut = float(p.poverty_rate.quantile(0.75))
    dist_cut_km = 30.0
    selected = p.index[(p.poverty_rate >= poverty_cut) & (p.nearest_open_km > dist_cut_km)].tolist()
    groups, adjacency = connected_components(p, selected, metric, rook=False)
    # Deterministic cluster IDs independent of source row order.
    groups = sorted(groups, key=lambda group: min(p.loc[group, 'GEOID'].astype(str)))
    cluster_id = {idx: f'P{n:02d}' for n, group in enumerate(groups, 1) for idx in group}
    # Tiny hand-check: each non-singleton component must contain at least one actual edge,
    # and every selected member must be assigned once.
    assert sum(map(len, groups)) == len(selected)
    for group in groups:
        if len(group) > 1:
            assert any(j in adjacency[i] for i in group for j in group if i != j)

    # Sensitivity grid: county poverty-rank cutoffs, distance cutoffs, and adjacency type.
    sensitivity = {}
    for quantile in (0.667, 0.75, 0.80):
        qval = float(p.poverty_rate.quantile(quantile))
        for dcut in (20.0, 30.0, 40.0):
            mask = (p.poverty_rate >= qval) & (p.nearest_open_km > dcut)
            for rook in (False, True):
                cc, _ = connected_components(p, p.index[mask].tolist(), metric, rook=rook)
                key = f'p{int(round(quantile*100))}_d{int(dcut)}_{"rook" if rook else "queen"}'
                sensitivity[key] = {'screened_tracts': int(mask.sum()), 'components': len(cc), 'sizes': sorted([len(x) for x in cc], reverse=True)}

    out = p.loc[selected].copy()
    out['cluster_id'] = [cluster_id[i] for i in selected]
    out['poverty_p75'] = poverty_cut
    out['distance_cut_km'] = dist_cut_km
    # Deliver polygon geometries in their source CRS, with concise, portable fields.
    keep = ['GEOID','NAME_shape','cluster_id','total_population_est','poverty_universe_est',
            'below_poverty_est','poverty_rate','nearest_open_km','nearest_hospital_id',
            'nearest_hospital_type','nearest_hospital_county','centroid_lat','centroid_lon',
            'poverty_p75','distance_cut_km','geometry']
    out = out[keep].rename(columns={'NAME_shape':'tract_name'})
    gpkg = out_dir / 'clusters.gpkg'
    if gpkg.exists(): gpkg.unlink()
    out.to_file(gpkg, layer='screened_tracts', driver='GPKG')

    summaries = []
    county_center_lon = float(p.centroid_lon.median())
    for group in groups:
        z = p.loc[group].copy()
        cid = cluster_id[group[0]]
        pop = float(z.total_population_est.sum())
        poor = float(z.below_poverty_est.sum())
        universe = float(z.poverty_universe_est.sum())
        lon = float(z.centroid_lon.mean())
        summaries.append({
            'cluster_id': cid, 'tract_count': len(z),
            'tract_geoid_list': ';'.join(sorted(z.GEOID.astype(str))),
            'tract_name_list': ';'.join(sorted(z.NAME_shape.astype(str))),
            'location_sector': 'eastern Pinal' if lon > county_center_lon else 'western Pinal',
            'estimated_total_population': int(round(pop)),
            'poverty_universe_est': int(round(universe)),
            'estimated_below_poverty': int(round(poor)),
            'poverty_rate_weighted': poor / universe if universe else np.nan,
            'nearest_open_distance_min_km': float(z.nearest_open_km.min()),
            'nearest_open_distance_mean_km': float(z.nearest_open_km.mean()),
            'nearest_open_distance_max_km': float(z.nearest_open_km.max()),
            'centroid_lat_mean': float(z.centroid_lat.mean()), 'centroid_lon_mean': lon,
            'nearest_hospital_types': ';'.join(sorted(set(z.nearest_hospital_type))),
            'selected_under_p80_30km_count': int(((z.poverty_rate >= p.poverty_rate.quantile(.80)) & (z.nearest_open_km > 30)).sum()),
            'selected_under_p75_20km_count': int(((z.poverty_rate >= poverty_cut) & (z.nearest_open_km > 20)).sum()),
        })
    summary = pd.DataFrame(summaries)
    summary.to_csv(out_dir / 'cluster_summary.csv', index=False)
    # Independent direct check of nearest facility for one tract (no KD-tree-derived result).
    sample_idx = selected[0] if selected else p.index[0]
    center = metric.loc[sample_idx].geometry.centroid
    direct = np.hypot(fac.geometry.x.to_numpy()-center.x, fac.geometry.y.to_numpy()-center.y).min()/1000
    assert abs(direct - float(p.loc[sample_idx, 'nearest_open_km'])) < 1e-8
    # Queen-vs-rook primary partition check is also represented in sensitivity grid.
    primary_rook, _ = connected_components(p, selected, metric, rook=True)
    assert sorted(map(len, primary_rook)) == sorted(map(len, groups))
    print(f'Wrote {gpkg} ({len(out)} tracts, {len(groups)} components); '
          f'Pinal tracts={len(p)}, valid AZ OPEN facilities={len(open_az)}, poverty p75={poverty_cut:.6f}')
    print('Sensitivity:', sensitivity)

if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--data-dir', default=os.environ.get('AGENT_DATA_DIR'))
    parser.add_argument('--out-dir', default=os.environ.get('AGENT_WORKSPACE', '.'))
    args = parser.parse_args()
    if not args.data_dir:
        parser.error('Provide --data-dir or set AGENT_DATA_DIR')
    main(args.data_dir, args.out_dir)
'''
(w/'analysis.py').write_text(script)
print('wrote',w/'analysis.py', 'chars',len(script))