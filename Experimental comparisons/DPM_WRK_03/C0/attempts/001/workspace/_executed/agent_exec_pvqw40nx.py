import os
w=os.environ['AGENT_WORKSPACE']
script=r'''#!/usr/bin/env python3
"""Build Broward County, FL open-hospital GIS deliverables from supplied inputs.

Selection: state=FL, county_fips=12011, status=OPEN (case/whitespace normalized).
Coordinates are interpreted as longitude/latitude in CRS84/EPSG:4326.
Run with AGENT_DATA_DIR and AGENT_WORKSPACE set, or pass no arguments.
"""
import os
from pathlib import Path
import pandas as pd
import geopandas as gpd
from shapely.geometry import shape, Point
import json

DATA = Path(os.environ.get('AGENT_DATA_DIR', '../input'))
OUT = Path(os.environ.get('AGENT_WORKSPACE', '.'))
OUT.mkdir(parents=True, exist_ok=True)
source = pd.read_csv(DATA / 'hospitals.csv', dtype=str, keep_default_na=False)
required = {'hospital_id','name','state','county','county_fips','latitude','longitude','beds','status'}
missing = required - set(source.columns)
if missing:
    raise ValueError(f'Missing required source columns: {sorted(missing)}')

def norm(col):
    return source[col].astype(str).str.strip().str.upper()
state = norm('state')
fips = source['county_fips'].astype(str).str.strip()
county = norm('county')
status = norm('status')
# Administrative source fields define scope; use official county FIPS as the county key.
target_county = (state.eq('FL') & fips.eq('12011'))
selected = target_county & status.eq('OPEN')

# Load county polygon for an independent point-in-county QA test.
with open(DATA / 'counties.geojson', encoding='utf-8') as f:
    counties = json.load(f)
feature = next((ft for ft in counties['features']
                if str(ft['properties'].get('GEOID','')).zfill(5) == '12011'), None)
if feature is None:
    raise ValueError('Broward County (GEOID 12011) not found in counties.geojson')
broward = shape(feature['geometry'])  # GeoJSON CRS84: x=lon, y=lat

lat = pd.to_numeric(source['latitude'].replace('', pd.NA), errors='coerce')
lon = pd.to_numeric(source['longitude'].replace('', pd.NA), errors='coerce')
coord_valid = lat.notna() & lon.notna() & lat.between(-90,90) & lon.between(-180,180)
beds_num = pd.to_numeric(source['beds'].replace('', pd.NA), errors='coerce')
beds_valid = beds_num.notna() & beds_num.gt(0) & (beds_num % 1 == 0)
within = pd.Series(pd.NA, index=source.index, dtype='boolean')
for i in source.index[target_county]:
    if bool(coord_valid.iloc[i]):
        within.iloc[i] = broward.covers(Point(float(lon.iloc[i]), float(lat.iloc[i])))

# Detailed row-level inclusion and validation audit for all source records.
reason = []
for i in source.index:
    if not state.iloc[i] == 'FL': reason.append('excluded: state is not FL')
    elif fips.iloc[i] != '12011': reason.append('excluded: county FIPS is not 12011')
    elif status.iloc[i] != 'OPEN': reason.append('excluded: status is not OPEN')
    else: reason.append('included: FL / Broward FIPS 12011 / OPEN')
audit = source.copy()
audit.insert(0, 'source_row', range(2, len(source)+2))
audit['included'] = selected.astype(bool)
audit['decision'] = reason
audit['coordinate_valid'] = coord_valid.astype(bool)
audit['broward_point_check'] = within
#audit beds parse QA (do not overwrite raw bed value)
audit['beds_positive_integer'] = beds_valid.astype(bool)
audit['duplicate_hospital_id'] = source['hospital_id'].duplicated(keep=False)
audit['county_name_matches_broward'] = county.eq('BROWARD')
audit.to_csv(OUT / 'audit.csv', index=False)

# Do not silently lose a selected record where a point cannot be made.
sel_idx = source.index[selected]
if not coord_valid.iloc[sel_idx].all():
    bad = source.loc[sel_idx[~coord_valid.iloc[sel_idx]], 'hospital_id'].tolist()
    raise ValueError(f'Selected records have missing/invalid coordinates: {bad}')
fac = source.loc[selected].copy().reset_index(drop=True)
fac['latitude'] = pd.to_numeric(fac['latitude'])
fac['longitude'] = pd.to_numeric(fac['longitude'])
fac['beds'] = pd.to_numeric(fac['beds'], errors='coerce').astype('Int64')
# Keep input columns and values (except numeric lat/lon/beds for GIS usability).
geometry = [Point(xy) for xy in zip(fac['longitude'], fac['latitude'])]
gdf = gpd.GeoDataFrame(fac, geometry=geometry, crs='EPSG:4326')
gdf.to_file(OUT / 'facilities.gpkg', layer='facilities', driver='GPKG', index=False)

# Basic post-write integrity checks.
check = gpd.read_file(OUT / 'facilities.gpkg', layer='facilities')
if len(check) != int(selected.sum()) or check.crs is None or check.crs.to_epsg() != 4326:
    raise RuntimeError('GeoPackage validation failed: count or CRS mismatch')
if not check.geometry.geom_type.eq('Point').all():
    raise RuntimeError('GeoPackage validation failed: non-point geometry')
print(f'Input rows={len(source)}; selected={len(check)}; audit rows={len(audit)}; '
      f'beds missing/invalid among selected={int((~beds_valid.iloc[sel_idx]).sum())}; '
      f'points outside Broward among selected={int((within.iloc[sel_idx] == False).sum())}')
'''
open(os.path.join(w,'analysis.py'),'w').write(script)
print('wrote',os.path.join(w,'analysis.py'))