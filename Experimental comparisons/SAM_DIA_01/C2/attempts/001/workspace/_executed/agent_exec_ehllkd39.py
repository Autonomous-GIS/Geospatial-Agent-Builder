import geopandas as gpd, pathlib, os, numpy as np, json
from shapely.ops import unary_union
from pyproj import CRS,Geod
root=pathlib.Path(os.environ['AGENT_DATA_DIR']); crs='EPSG:32128'
rll=gpd.read_file(root/'roads_pa.gpkg',layer='roads'); rll=rll[rll.county_geoid=='42027'].copy()
tll=gpd.read_file(root/'tracts_pa.gpkg',layer='tracts'); tll=tll[tll.GEOID.str.startswith('42027')].copy()
cll=gpd.read_file(root/'counties.geojson'); cll=cll[cll.GEOID.astype(str)=='42027'].copy()
rr=rll.to_crs(crs); tt=tll.to_crs(crs); cc=cll.to_crs(crs).geometry.iloc[0]; tu=unary_union(list(tt.geometry))
geom_types=rll.geom_type.value_counts().to_dict()
print(json.dumps({'road_geometry_types':geom_types,'null':int(rll.geometry.isna().sum()),'empty':int(rll.geometry.is_empty.sum()),'invalid':int((~rll.geometry.is_valid).sum()),'linearid_unique':int(rll.LINEARID.nunique()),'mtfcc_null':int(rll.MTFCC.isna().sum()),'rttyp_null':int(rll.RTTYP.isna().sum()),'mtfcc':rll.MTFCC.value_counts().to_dict(),'rttyp':rll.RTTYP.value_counts(dropna=False).to_dict(),'source_bounds':rll.total_bounds.tolist(),'crs_area':CRS.from_epsg(32128).area_of_use.bounds,'area_county_sqkm':cc.area/1e6,'area_tract_union_sqkm':tu.area/1e6,'tract_minus_county_sqkm':tu.difference(cc).area/1e6,'county_minus_tract_sqkm':cc.difference(tu).area/1e6,'county_road_nonempty':int((rr.geometry.intersection(cc).map(lambda x:x.length)>1e-8).sum()),'county_crop_by_tract_reconcile':None},indent=2))