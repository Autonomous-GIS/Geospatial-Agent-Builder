#!/usr/bin/env python3
"""Diagnose tract road-centerline density in Maricopa County, Arizona.
Inputs are read-only GeoPackages in AGENT_DATA_DIR; outputs go to AGENT_WORKSPACE.
Measure is clipped mapped centerline length / tract land area (km/km2).
"""
import os
from pathlib import Path
import numpy as np
import pandas as pd
import geopandas as gpd
from shapely.strtree import STRtree
from shapely import normalize, to_wkb

DATA = Path(os.environ['AGENT_DATA_DIR'])
OUT = Path(os.environ['AGENT_WORKSPACE'])
TRACT_FILE, ROAD_FILE = DATA/'tracts_az.gpkg', DATA/'roads_az.gpkg'
TARGET = '04013'
CRS_METRIC = 'EPSG:26912' # NAD83 / UTM zone 12N; appropriate for Maricopa County

# Keep all valid Census tracts in county; source ALAND is Census land area in m2.
tracts = gpd.read_file(TRACT_FILE, where="STATEFP = '04' AND COUNTYFP = '013'")
if tracts.empty: raise RuntimeError('No Maricopa tracts found')
tracts = tracts.to_crs(CRS_METRIC).reset_index(drop=True)
tracts['geom_area_m2'] = tracts.geometry.area
tracts['aland_m2'] = pd.to_numeric(tracts.ALAND, errors='coerce')
# Select statewide roads by county-bounds bbox rather than relying only on county_geoid,
# so a neighboring-county-tagged segment that actually crosses a tract is not omitted.
ll = tracts.to_crs('EPSG:4326')
bounds = tuple(ll.total_bounds)
roads = gpd.read_file(ROAD_FILE, bbox=bounds).to_crs(CRS_METRIC).reset_index(drop=True)
roads = roads.loc[roads.geometry.notna() & ~roads.geometry.is_empty].copy().reset_index(drop=True)
# Only linework spatially intersecting the selected tract union can contribute.
tract_geoms = list(tracts.geometry)
road_geoms = list(roads.geometry)
tree = STRtree(road_geoms)

# Compute feature-preserving tract clips, along with lengths coincident with tract
# boundaries. Do not dissolve roads: source-feature duplicate sensitivity is measured below.
rec=[]
for ti, tg in enumerate(tract_geoms):
    ids = tree.query(tg, predicate='intersects')
    clip_len = boundary_len = local_len = 0.0
    hit_count = 0
    for ri in ids:
        rg = road_geoms[int(ri)]
        part = rg.intersection(tg)
        if part.is_empty: continue
        length = part.length
        if length <= 0: continue
        clip_len += length
        hit_count += 1
        # Exact overlap with this polygon's boundary; only line components have length.
        boundary_len += part.intersection(tg.boundary).length
        if roads.iloc[int(ri)].MTFCC == 'S1400': local_len += length
    rec.append((clip_len, boundary_len, hit_count, local_len))
lengths = np.asarray(rec, dtype=float)
tracts['road_length_m'] = lengths[:,0]
tracts['boundary_length_m'] = lengths[:,1]
tracts['intersecting_feature_count'] = lengths[:,2].astype(int)
tracts['mtfcc_S1400_length_m'] = lengths[:,3]
tracts['mtfcc_S1400_share_pct'] = np.where(tracts.road_length_m>0,100*tracts.mtfcc_S1400_length_m/tracts.road_length_m,0)
tracts['area_km2'] = tracts.geom_area_m2 / 1e6
tracts['aland_km2'] = tracts.aland_m2 / 1e6
tracts['density_km_per_km2'] = (tracts.road_length_m/1000) / tracts.area_km2
tracts['density_census_aland_km_per_km2'] = (tracts.road_length_m/1000) / tracts.aland_km2
tracts['boundary_share_pct'] = np.where(tracts.road_length_m>0,100*tracts.boundary_length_m/tracts.road_length_m,0)
# Sensitivity: half-allocate line length exactly coincident with polygon boundary.
tracts['density_half_boundary_km_per_km2'] = ((tracts.road_length_m-0.5*tracts.boundary_length_m)/1000)/tracts.area_km2
# Geometry-vintage attributes and road source assignment diagnostics.
tracts['area_vs_aland_pct'] = 100*(tracts.geom_area_m2/tracts.aland_m2-1)

# Exact coincident geometry duplicates (direction-independent). This is only a
# sensitivity, retaining one representative per exact geometry; not automatic deletion,
keys = [to_wkb(normalize(g)) for g in road_geoms]
_, first_idx, inverse, counts = np.unique(np.asarray(keys, dtype=object), return_index=True, return_inverse=True, return_counts=True)
keep = np.zeros(len(keys), dtype=bool)
keep[first_idx] = True
uniq_tree = STRtree([road_geoms[i] for i in np.flatnonzero(keep)])
uniq_geoms = [road_geoms[i] for i in np.flatnonzero(keep)]
uniq_len = np.zeros(len(tracts), dtype=float)
uniq_boundary_len = np.zeros(len(tracts), dtype=float)
for ti,tg in enumerate(tract_geoms):
    for ri in uniq_tree.query(tg,predicate='intersects'):
        part=uniq_geoms[int(ri)].intersection(tg)
        if not part.is_empty:
            uniq_len[ti] += part.length
            uniq_boundary_len[ti] += part.intersection(tg.boundary).length
tracts['road_length_unique_geometry_m'] = uniq_len
tracts['density_unique_geometry_km_per_km2'] = (uniq_len/1000)/tracts.area_km2
tracts['density_unique_half_boundary_km_per_km2'] = ((uniq_len-0.5*uniq_boundary_len)/1000)/tracts.area_km2
tracts['exact_duplicate_reduction_pct'] = np.where(tracts.road_length_m>0,100*(tracts.road_length_m-uniq_len)/tracts.road_length_m,0).clip(min=0)
# Identify any features intersecting county tracts but tagged to another county.
county_tag = roads.county_geoid.astype(str).eq(TARGET).to_numpy()
foreign_len = np.zeros(len(tracts), dtype=float)
for ti,tg in enumerate(tract_geoms):
    for ri in tree.query(tg,predicate='intersects'):
        ri=int(ri)
        if county_tag[ri]: continue
        part=road_geoms[ri].intersection(tg)
        if not part.is_empty: foreign_len[ti]+=part.length
tracts['noncounty_tagged_length_m'] = foreign_len
tracts['noncounty_tagged_share_pct'] = np.where(tracts.road_length_m>0,100*foreign_len/tracts.road_length_m,0)

# Robust upper-tail flags use Tukey fences on raw density, and top 1% rank; values retained.
x=tracts.density_km_per_km2
q1,q3=x.quantile([.25,.75]); iqr=q3-q1
fence=q3+1.5*iqr
tracts['upper_outlier_1_5IQR'] = x>fence
tracts['top_1pct'] = x>=x.quantile(.99)
tracts['smallest_5pct_area'] = tracts.area_km2<=tracts.area_km2.quantile(.05)
tracts['boundary_sensitive_10pct'] = tracts.boundary_share_pct>=10
tracts['exact_duplicate_sensitive_5pct'] = tracts.exact_duplicate_reduction_pct>=5
tracts['very_small_area_lt_1km2'] = tracts.area_km2<1
tracts['geometry_valid'] = tracts.geometry.is_valid
tracts['geometry_part_count'] = tracts.geometry.apply(lambda g: len(g.geoms) if g.geom_type=='MultiPolygon' else 1)

# Comparison fields are sufficient to interpret both extremes and ordinary references.
tracts['density_rank'] = tracts.density_km_per_km2.rank(method='min', ascending=False).astype(int)
cols=['density_rank','GEOID','NAME','NAMELSAD','area_km2','aland_km2','area_vs_aland_pct','road_length_m','road_length_unique_geometry_m','boundary_length_m','boundary_share_pct','density_km_per_km2','density_census_aland_km_per_km2','density_half_boundary_km_per_km2','density_unique_geometry_km_per_km2','exact_duplicate_reduction_pct','intersecting_feature_count','mtfcc_S1400_length_m','mtfcc_S1400_share_pct','density_unique_half_boundary_km_per_km2','noncounty_tagged_length_m','noncounty_tagged_share_pct','upper_outlier_1_5IQR','top_1pct','smallest_5pct_area','very_small_area_lt_1km2','boundary_sensitive_10pct','exact_duplicate_sensitive_5pct','geometry_valid','geometry_part_count']
out=tracts[cols].sort_values('density_km_per_km2',ascending=False)
out.to_csv(OUT/'results.csv',index=False,float_format='%.6f')

# Summary diagnostics / note generated below by user-facing output writer.
summary={
 'n_tracts':len(tracts),'n_road_features_bbox':len(roads),'n_duplicate_geom_features':int(len(roads)-keep.sum()),
 'n_duplicate_geom_groups':int((counts>1).sum()),'total_length_m':float(tracts.road_length_m.sum()),
 'total_length_unique_geometry_m':float(uniq_len.sum()),'tract_union_sum_area_km2':float(tracts.area_km2.sum()),
 'median_density':float(x.median()),'q1':float(q1),'q3':float(q3),'iqr_fence':float(fence),
 'n_outliers':int((x>fence).sum()),'n_geoms_invalid':int((~tracts.geometry_valid).sum()),
 'max_density_geoid':str(tracts.loc[x.idxmax(),'GEOID']),
 'median_area_km2':float(tracts.area_km2.median()),'n_area_lt_1km2':int((tracts.area_km2<1).sum()),
 'median_area_vs_aland_pct':float(tracts.area_vs_aland_pct.median()),
 'total_boundary_len_m':float(tracts.boundary_length_m.sum()),
 'boundary_share_total_pct':float(100*tracts.boundary_length_m.sum()/tracts.road_length_m.sum()),
 'n_noncounty_positive':int((tracts.noncounty_tagged_length_m>0.01).sum()),
 'n_noncounty_positive_densities':int((tracts.noncounty_tagged_share_pct>0.01).sum()),
 'n_tagged_features':int(roads.county_geoid.astype(str).eq(TARGET).sum()),
}
# Top 20 & useful comparison profile
rank=tracts.sort_values('density_km_per_km2',ascending=False)
summary['top']=rank.head(20)[['GEOID','NAME','area_km2','road_length_m','density_km_per_km2','boundary_share_pct','exact_duplicate_reduction_pct','density_half_boundary_km_per_km2','density_unique_geometry_km_per_km2','density_unique_half_boundary_km_per_km2','mtfcc_S1400_share_pct']].to_dict('records')
summary['low_density_reference']=rank.tail(5)[['GEOID','NAME','area_km2','road_length_m','density_km_per_km2']].to_dict('records')
summary['density_quantiles']={str(q):float(x.quantile(q)) for q in [.5,.9,.95,.99,1]}
(OUT/'diagnostics.json').write_text(__import__('json').dumps(summary,indent=2))
print(__import__('json').dumps({k:v for k,v in summary.items() if k not in ('top','low_density_reference')},indent=2))
print('TOP10')
print(rank[['GEOID','NAME','area_km2','road_length_m','density_km_per_km2','boundary_share_pct','exact_duplicate_reduction_pct','density_half_boundary_km_per_km2','density_unique_geometry_km_per_km2']].head(10).to_string(index=False))
