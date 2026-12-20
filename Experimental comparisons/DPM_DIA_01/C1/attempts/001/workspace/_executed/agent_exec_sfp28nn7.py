import os, geopandas as gpd, pandas as pd, numpy as np, shapely, json
from datetime import date
from pyproj import CRS
D=os.environ['AGENT_DATA_DIR']; W=os.environ['AGENT_WORKSPACE']
os.makedirs(W,exist_ok=True)
roads=gpd.read_file(os.path.join(D,'roads_wa.gpkg'),layer='roads')
counties=gpd.read_file(os.path.join(D,'counties.geojson'))
king_row=counties[counties['GEOID'].astype(str)=='53033']
if len(king_row)!=1: raise ValueError('Expected exactly one King County polygon GEOID 53033')
work_crs='EPSG:26910'  # NAD83 / UTM zone 10N; suitable local metric CRS
poly=king_row.to_crs(work_crs).geometry.union_all()
roads_m=roads.to_crs(work_crs)
# Spatial selection then exact boundary clip. Spatial predicate excludes wholly external features.
ix=roads_m.sindex.query(poly,predicate='intersects')
cand=roads_m.iloc[np.sort(ix)].copy()
source_len=cand.geometry.length
clipgeom=cand.geometry.intersection(poly)
clip_len=clipgeom.length
# retain positive-length linework only; a point-only touch is not a road-coverage segment
keep=(~clipgeom.is_empty)&(clip_len>0)&clipgeom.geom_type.isin(['LineString','MultiLineString'])
out=cand.loc[keep].copy()
out['src_len_m']=source_len.loc[keep].astype(float).values
out['length_m']=clip_len.loc[keep].astype(float).values
out['was_clipped']=(out['src_len_m']-out['length_m']>0.01).astype('int8').values
out['source_county_match']=(out['county_geoid'].astype(str)=='53033').astype('int8')
out['fullname_missing']=out['FULLNAME'].isna().astype('int8')
out['rttyp_missing']=out['RTTYP'].isna().astype('int8')
out['linearid_duplicate']=out['LINEARID'].duplicated(keep=False).astype('int8')
mtfcc_groups={'S1100':'primary_road','S1200':'secondary_road','S1400':'local_road','S1500':'vehicular_trail','S1630':'ramp','S1640':'service_drive','S1710':'walkway_pedestrian_trail','S1720':'stairway','S1730':'alley','S1740':'private_service_road','S1750':'private_other_road','S1780':'parking_lot_road','S1820':'bike_path_trail'}
out['coverage_group']=out['MTFCC'].map(mtfcc_groups).fillna('unclassified')
out=out.set_geometry(clipgeom.loc[keep]).set_crs(work_crs,allow_override=True)
# compact all result columns, retain supplied attrs verbatim and add documented derived fields
print('final n',len(out),'duplicates',int(out.LINEARID.duplicated(keep=False).sum()),'geometry types',out.geom_type.value_counts().to_dict())
print('boundary stats:',len(roads[roads.county_geoid.eq('53033')]),len(cand),int((cand.county_geoid.eq('53033')).sum()),int((cand.county_geoid.ne('53033')).sum()),int((roads.county_geoid.eq('53033').sum()-roads_m.loc[roads.county_geoid.eq('53033')].geometry.intersects(poly).sum())))
print('clipped',int(out.was_clipped.sum()),'nonmatch',int((out.source_county_match==0).sum()),'mtfcc',out.MTFCC.value_counts().to_dict(),'name missing',int(out.FULLNAME.isna().sum()),'rttyp missing',int(out.RTTYP.isna().sum()))
