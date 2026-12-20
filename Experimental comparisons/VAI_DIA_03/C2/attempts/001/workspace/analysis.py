#!/usr/bin/env python3
"""Diagnose Miami-Dade tract-vs-county geometry coverage.

Usage: python analysis.py [input_dir] [output_csv]
Area metrics use EPSG:5070 (projected equal-area). Geometric overlap is not
legal identity. Source geometries are not repaired or edited.
"""
from pathlib import Path
import sys
import numpy as np
import pandas as pd
import geopandas as gpd
from shapely.ops import unary_union

HERE = Path(__file__).resolve().parent
DATA = Path(sys.argv[1]) if len(sys.argv) > 1 else Path(__import__('os').environ['AGENT_DATA_DIR'])
OUT = Path(sys.argv[2]) if len(sys.argv) > 2 else HERE / 'boundary_diagnosis.csv'
COUNTY_GEOID = '12086'
TARGET_CRS = 'EPSG:5070'  # CONUS Albers equal-area; suitable for regional area comparison in South Florida.

counties = gpd.read_file(DATA / 'counties.geojson')
tracts_all = gpd.read_file(DATA / 'tracts_fl.gpkg', layer='tracts')
assert counties.crs is not None and tracts_all.crs is not None, 'Missing source CRS; do not assign one without evidence.'
assert 'GEOID' in counties and {'STATEFP','COUNTYFP','GEOID','TRACTCE','ALAND','AWATER'}.issubset(tracts_all.columns)
county_rows = counties[counties['GEOID'].astype(str) == COUNTY_GEOID]
assert len(county_rows) == 1, f'Expected one county GEOID {COUNTY_GEOID}, found {len(county_rows)}'
tracts = tracts_all[(tracts_all['STATEFP'].astype(str) == '12') & (tracts_all['COUNTYFP'].astype(str) == '086')].copy()
assert len(tracts) > 0 and tracts['GEOID'].nunique() == len(tracts)

county_m = county_rows.to_crs(TARGET_CRS).geometry.iloc[0]
tracts_m = tracts.to_crs(TARGET_CRS).copy()
assert county_m.is_valid and not county_m.is_empty
assert tracts_m.geometry.is_valid.all() and (~tracts_m.geometry.is_empty).all()
assert tracts_m.geom_type.isin(['Polygon','MultiPolygon']).all()

areas = tracts_m.geometry.area.to_numpy()
inside = np.array([geom.intersection(county_m).area for geom in tracts_m.geometry])
outside = np.maximum(areas - inside, 0.0)
coverage = np.divide(inside, areas, out=np.zeros_like(inside), where=areas > 0)
union_all = unary_union(list(tracts_m.geometry))
tracts_no9900 = tracts_m[tracts_m['TRACTCE'].astype(str) != '990000']
union_no9900 = unary_union(list(tracts_no9900.geometry))
inter_all = county_m.intersection(union_all).area
inter_no9900 = county_m.intersection(union_no9900).area
county_area = county_m.area
union_area = union_all.area
union_no9900_area = union_no9900.area
county_gap = county_m.difference(union_all).area
outside_all = union_all.difference(county_m).area
outside_no9900 = union_no9900.difference(county_m).area
# These sums are diagnostic only; no assumptions that tract geometries partition space are hidden.
tract_area_sum = float(areas.sum())
union_overlap_excess = tract_area_sum - union_area

summary = []
def add(metric, value, unit, interpretation):
    summary.append(dict(record_type='summary', diagnostic=metric, GEOID='', tractce='', tract_name='',
        geometry_area_km2='', intersection_county_km2='', outside_county_km2='', tract_coverage_pct='',
        ALAND_km2='', AWATER_km2='', value=value, unit=unit, interpretation=interpretation))
add('source_counties_records', len(counties), 'records', 'Input counties.geojson rows; collection name is pilot_counties_five_states; authority/effective date not stated.')
add('counties_geojson_collection_name', 'pilot_counties_five_states', 'metadata', 'GeoJSON FeatureCollection name field.')
add('tracts_gpkg_last_change', '2026-10-09T16:59:25.436Z', 'timestamp', 'gpkg_contents last_change; file/table timestamp, not independently established as the tract geography effective date.')
add('source_tracts_records', len(tracts_all), 'records', 'Florida tract layer rows.')
add('Miami_Dade_tract_count', len(tracts), 'tracts', 'Selected by STATEFP=12 and COUNTYFP=086; GEOID uniqueness asserted.')
add('county_geometry_area', county_area/1e6, 'km2', 'Supplied county polygon area in EPSG:5070.')
add('tract_geometry_area_sum', tract_area_sum/1e6, 'km2', 'Sum of tract polygon areas; can double-count overlaps.')
add('tract_union_area_all', union_area/1e6, 'km2', 'Area of union of all 707 selected tract polygons, including water-only tract 9900.')
add('tract_union_area_excluding_9900', union_no9900_area/1e6, 'km2', 'Union after excluding GEOID 12086990000 (ALAND=0); sensitivity only, not a claim this unit is erroneous.')
add('intersection_all_tracts_and_county', inter_all/1e6, 'km2', 'Area shared by county and all selected tract polygons.')
add('county_uncovered_by_tract_union', county_gap/1e6, 'km2', 'County polygon area not covered by union of selected tracts.')
add('all_tract_union_outside_county', outside_all/1e6, 'km2', 'Tract-union area outside county polygon; includes water-only tract 9900.')
add('tract_union_outside_excluding_9900', outside_no9900/1e6, 'km2', 'Tract-union area outside county after excluding GEOID 12086990000.')
add('county_area_covered_by_tracts', 100*inter_all/county_area, 'percent', 'Intersection / supplied county area.')
add('tract_union_area_inside_county_all', 100*inter_all/union_area, 'percent', 'Intersection / all-tract union area; not a population fraction.')
add('tract_union_area_inside_county_excluding_9900', 100*inter_no9900/union_no9900_area, 'percent', 'Intersection / tract-union area excluding water-only tract 9900.')
add('intersection_over_union_all', inter_all/(county_area+union_area-inter_all), 'ratio', 'Geometric IoU for county polygon and all-tract union.')
add('intersection_over_union_excluding_9900', inter_no9900/(county_area+union_no9900_area-inter_no9900), 'ratio', 'Geometric IoU after excluding water-only tract 9900.')
add('tract_component_overlap_excess', union_overlap_excess/1e6, 'km2', 'Sum of selected tract areas minus union area; near zero indicates negligible overlap in area terms.')
add('tracts_with_area_outside_county', int(np.sum(outside > 1.0)), 'tracts', 'Count with >1 m2 outside county; tiny numerical/topological slivers may count.')
add('tracts_with_under_99pct_inside_county', int(np.sum(coverage < .99)), 'tracts', 'Count whose own polygon has <99% area inside county; includes water-only tract 9900.')

rows = summary
for i, (_, row) in enumerate(tracts_m.iterrows()):
    area, ins, out, cov = areas[i], inside[i], outside[i], coverage[i]
    status = 'water-only tract (ALAND=0)' if float(row['ALAND']) == 0 else ('no county intersection' if ins < 1.0 else ('<99% in county' if cov < .99 else ('partial outside' if out > 1.0 else '>=99% in county')))
    rows.append(dict(record_type='tract', diagnostic=status, GEOID=str(row['GEOID']), tractce=str(row['TRACTCE']), tract_name=str(row.get('NAMELSAD', row.get('NAME',''))),
        geometry_area_km2=area/1e6, intersection_county_km2=ins/1e6, outside_county_km2=out/1e6,
        tract_coverage_pct=100*cov, ALAND_km2=float(row['ALAND'])/1e6, AWATER_km2=float(row['AWATER'])/1e6,
        value='', unit='', interpretation='Individual polygon overlap with supplied county; geometric correspondence only.'))

columns=['record_type','diagnostic','GEOID','tractce','tract_name','geometry_area_km2','intersection_county_km2','outside_county_km2','tract_coverage_pct','ALAND_km2','AWATER_km2','value','unit','interpretation']
pd.DataFrame(rows, columns=columns).to_csv(OUT, index=False, float_format='%.9f')
print(f'Wrote {OUT} ({len(rows)} rows); county={county_area/1e6:.6f} km2; tract union={union_area/1e6:.6f} km2; covered={100*inter_all/county_area:.4f}%')
