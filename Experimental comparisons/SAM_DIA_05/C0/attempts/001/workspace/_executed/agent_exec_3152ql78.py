import os, textwrap
w=os.environ['AGENT_WORKSPACE']
script=r'''#!/usr/bin/env python3
"""Maricopa County tract road-density audit.

Reads tracts_az.gpkg and roads_az.gpkg from AGENT_DATA_DIR; writes
results.csv to AGENT_WORKSPACE (or --output directory). Uses local projected
EPSG:26912 lengths and tract Census ALAND area.
"""
import argparse
import os
from pathlib import Path
import numpy as np
import pandas as pd
import geopandas as gpd
import shapely


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--input-dir', default=os.environ.get('AGENT_DATA_DIR'))
    ap.add_argument('--output-dir', default=os.environ.get('AGENT_WORKSPACE', '.'))
    args = ap.parse_args()
    if not args.input_dir:
        ap.error('set AGENT_DATA_DIR or pass --input-dir')
    src = Path(args.input_dir)
    out = Path(args.output_dir)
    out.mkdir(parents=True, exist_ok=True)

    tracts = gpd.read_file(src / 'tracts_az.gpkg')
    tracts = tracts[(tracts['STATEFP'] == '04') & (tracts['COUNTYFP'] == '013')].copy()
    tracts = tracts.reset_index(drop=True)
    # Road features carry county_geoid; keeping the county's records prevents
    # adjacent-county networks from being included just because they touch a tract.
    roads = gpd.read_file(src / 'roads_az.gpkg', where="county_geoid = '04013'")
    roads = roads.reset_index(drop=True)
    if tracts.empty or roads.empty:
        raise RuntimeError('No Maricopa tracts or county-attributed road features found')
    if tracts.crs is None or roads.crs is None:
        raise RuntimeError('Input geometry CRS is missing')

    crs = 'EPSG:26912'  # UTM zone 12N, metres
    t = tracts.to_crs(crs)
    r = roads.to_crs(crs)
    # Pair every road feature with every tract it touches. Then clip to each
    # polygon: summing the *whole* feature per intersected tract is a useful
    # deliberately-naive diagnostic, not the density estimate.
    pairs = gpd.sjoin(r[['geometry']], t[['geometry']], how='inner', predicate='intersects')
    ri = pairs.index.to_numpy()
    ti = pairs['index_right'].to_numpy()
    rg = r.geometry.to_numpy()
    tg = t.geometry.to_numpy()
    clipped = shapely.intersection(rg[ri], tg[ti])
    boundary_part = shapely.intersection(rg[ri], shapely.boundary(tg[ti]))
    clipped_m = shapely.length(clipped)
    boundary_m = shapely.length(boundary_part)
    whole_m = shapely.length(rg[ri])

    pair_data = pd.DataFrame({
        'tract_index': ti,
        'clipped_m': clipped_m,
        'boundary_m': boundary_m,
        'whole_feature_m': whole_m,
        'intersecting_feature_count': 1,
    })
    sums = pair_data.groupby('tract_index').sum(numeric_only=True)
    sums = sums.reindex(range(len(tracts)), fill_value=0)

    land_km2 = tracts['ALAND'].to_numpy(dtype='float64') / 1e6
    if np.any(land_km2 <= 0):
        raise RuntimeError('Nonpositive Census ALAND encountered')
    geom_area_km2 = t.geometry.area.to_numpy() / 1e6
    road_km = sums['clipped_m'].to_numpy() / 1000
    boundary_km = sums['boundary_m'].to_numpy() / 1000
    full_feature_km = sums['whole_feature_m'].to_numpy() / 1000
    # Boundary-coincident lengths belong to both adjacent polygons under the
    # ordinary intersection rule; provide a sensitivity measure excluding them.
    interior_km = np.maximum(road_km - boundary_km, 0)

    result = pd.DataFrame({
        'GEOID': tracts['GEOID'].astype(str),
        'tract_name': tracts['NAMELSAD'].astype(str),
        'land_area_km2': land_km2,
        'projected_polygon_area_km2': geom_area_km2,
        'polygon_vs_land_area_pct': 100 * (geom_area_km2 / land_km2 - 1),
        'clipped_road_length_km': road_km,
        'road_density_km_per_km2': road_km / land_km2,
        'boundary_coincident_road_km': boundary_km,
        'boundary_share_of_clipped_length_pct': np.divide(100 * boundary_km, road_km,
                out=np.zeros_like(road_km), where=road_km > 0),
        'density_excluding_boundary_coincident_km_per_km2': interior_km / land_km2,
        'intersecting_full_feature_km_naive': full_feature_km,
        'naive_full_feature_density_km_per_km2': full_feature_km / land_km2,
        'naive_to_clipped_length_ratio': np.divide(full_feature_km, road_km,
                out=np.zeros_like(road_km), where=road_km > 0),
        'intersecting_road_feature_count': sums['intersecting_feature_count'].to_numpy(dtype=int),
    })
    result['density_rank'] = result['road_density_km_per_km2'].rank(method='min', ascending=False).astype(int)
    result['land_area_rank_smallest_first'] = result['land_area_km2'].rank(method='min', ascending=True).astype(int)
    result['above_county_95th_percentile'] = result['road_density_km_per_km2'] >= result['road_density_km_per_km2'].quantile(.95)
    result = result.sort_values(['density_rank', 'GEOID']).reset_index(drop=True)
    result.to_csv(out / 'results.csv', index=False, float_format='%.6f')
    print(f'Wrote {out / "results.csv"}: {len(result)} tracts; {len(roads)} county-attributed road features')
    print(f"Density p50={result.road_density_km_per_km2.median():.3f}, p95={result.road_density_km_per_km2.quantile(.95):.3f}, max={result.road_density_km_per_km2.max():.3f} km/km2")

if __name__ == '__main__':
    main()
'''
open(os.path.join(w,'analysis.py'),'w').write(script)
print(os.path.join(w,'analysis.py'))