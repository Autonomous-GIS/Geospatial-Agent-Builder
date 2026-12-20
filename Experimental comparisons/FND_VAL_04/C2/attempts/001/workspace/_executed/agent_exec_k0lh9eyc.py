import os, json, time, math
from pathlib import Path
import geopandas as gpd
import pandas as pd
import numpy as np
import shapely
from shapely.geometry import LineString, MultiLineString, GeometryCollection
from shapely.ops import unary_union
from pyproj import CRS
root=Path(os.environ['AGENT_DATA_DIR']); ws=Path(os.environ['AGENT_WORKSPACE']); ws.mkdir(exist_ok=True)
# Read authoritative supplied county geometry and matching tract records
counties=gpd.read_file(root/'counties.geojson')
county=counties.loc[counties['GEOID'].astype(str)=='53033'].copy()
assert len(county)==1 and county.iloc[0]['NAME']=='King'
tracts=gpd.read_file(root/'tracts_wa.gpkg',layer='tracts',where="STATEFP='53' AND COUNTYFP='033'")
assert len(tracts)==tracts.GEOID.nunique() and len(tracts)>0
roads_path=root/'roads_wa.gpkg'
# Two independent candidate populations: county attribute-tagged and spatial bbox source population.
roads_tag=gpd.read_file(roads_path,layer='roads',where="county_geoid='53033'")
bbox=(-122.70,46.95,-120.90,47.90)
roads_sp=gpd.read_file(roads_path,layer='roads',bbox=bbox)
# Projected local measurement / overlay CRS (metres)
measure_crs='EPSG:32610'
county_m=county.to_crs(measure_crs)
tracts_m=tracts.to_crs(measure_crs)
roads_tag_m=roads_tag.to_crs(measure_crs)
roads_sp_m=roads_sp.to_crs(measure_crs)
county_geom=county_m.geometry.iloc[0]
# Geometry audit helpers
def audit(gdf):
    s=gdf.geometry
    return {'rows':len(gdf),'null':int(s.isna().sum()),'empty':int(s.is_empty.sum()),'invalid':int((~s.is_valid & s.notna()).sum()),'types':{str(k):int(v) for k,v in s.geom_type.value_counts(dropna=False).items()}}
def lineal_parts(g):
    if g is None or g.is_empty: return []
    if isinstance(g,LineString): return [g] if g.length>0 else []
    if isinstance(g,MultiLineString): return [x for x in g.geoms if not x.is_empty and x.length>0]
    if isinstance(g,GeometryCollection): return [part for child in g.geoms for part in lineal_parts(child)]
    return []
def clipped_records(gdf, mask):
    arr=[]
    for geom in gdf.geometry.array:
        if geom is None or geom.is_empty: arr.append(None)
        else: arr.append(geom.intersection(mask))
    return arr
# Clip spatially selected road lines to county and tag population to the identical county geometry.
t0=time.time()
sp_clip=clipped_records(roads_sp_m,county_geom)
tag_clip=clipped_records(roads_tag_m,county_geom)
sp_lengths=np.array([sum(p.length for p in lineal_parts(g)) for g in sp_clip],dtype=float)
tag_lengths=np.array([sum(p.length for p in lineal_parts(g)) for g in tag_clip],dtype=float)
sp_rows=int((sp_lengths>0).sum()); tag_rows=int((tag_lengths>0).sum())
sp_total=float(sp_lengths.sum()/1000); tag_total=float(tag_lengths.sum()/1000)
# tract polygons intersect county boundary to make spatial support consistent
tracts_m['geom_county']=tracts_m.geometry.intersection(county_geom)
tract_geoms=list(tracts_m['geom_county'])
tract_union=unary_union(tract_geoms)
county_area=county_geom.area
tract_area_sum=float(sum(g.area for g in tract_geoms if g is not None and not g.is_empty))
tract_union_area=float(tract_union.area)
# spatial index candidate lookups of all lines in bbox population; intersection by tract
sindex=roads_sp_m.sindex
per=[]
for idx,row in tracts_m.iterrows():
    tg=row['geom_county']
    if tg is None or tg.is_empty:
        per.append((row.GEOID,row.NAMELSAD,0.0,0,0)); continue
    cand=np.asarray(sindex.query(tg,predicate='intersects'),dtype=int)
    lens=0.0; nline=0; npositive=0
    for j in cand:
        geom=roads_sp_m.geometry.iloc[j]
        inter=geom.intersection(tg)
        parts=lineal_parts(inter)
        if parts:
            nline+=1
            ll=sum(p.length for p in parts)
            lens+=ll
            if ll>0:npositive+=1
    per.append((row.GEOID,row.NAMELSAD,lens/1000,nline,npositive))
tract_df=pd.DataFrame(per,columns=['GEOID','NAMELSAD','road_length_km','intersected_line_feature_count','positive_length_feature_count'])
tract_sum=float(tract_df.road_length_km.sum())
# Independent ellipsoidal measurement of the county-clipped spatial population.
# Transform the clipped projected line pieces back to geographic coordinates and sum geodesic lengths.
geod=CRS.from_epsg(4326).get_geod()
# Use projected clipping geometry with shapely transform by GeoSeries conversion; process nonempty clips only
clip_geoms=[g for g in sp_clip if g is not None and not g.is_empty]
clip_geo=gpd.GeoSeries(clip_geoms,crs=measure_crs).to_crs('EPSG:4326')
geod_km=0.0
for g in clip_geo.array:
    for p in lineal_parts(g): geod_km += abs(geod.geometry_length(p))/1000
# Tag-vs-spatial source comparison; counts and duplicate ids.
rep_id=int(roads_sp.LINEARID.duplicated().sum())
rep_tag=int(roads_tag.LINEARID.duplicated().sum())
# Measure geodesic difference against projected county estimate.
# Validate aggregate equality and data quality.
tract_ids=set(tracts.GEOID)
assert len(tract_df)==len(tracts) and set(tract_df.GEOID)==tract_ids
assert np.isfinite(tract_df.road_length_km).all() and (tract_df.road_length_km>=0).all()
# Persist account table at useful precision.
tract_df.to_csv(ws/'tract_road_accounts.csv',index=False,float_format='%.9f')
summary={
 'county':{'geoid':'53033','name':'King','source_file':'counties.geojson'},
 'crs':measure_crs,'bbox':bbox,
 'audits':{'county':audit(county),'tracts':audit(tracts),'roads_county_tag':audit(roads_tag),'roads_spatial_bbox':audit(roads_sp)},
 'roads_spatial_bbox_count':len(roads_sp),'roads_county_tag_count':len(roads_tag),
 'roads_spatial_bbox_ids_duplicate_rows':rep_id,'roads_county_tag_ids_duplicate_rows':rep_tag,
 'county_spatial_clipped_positive_feature_count':sp_rows,'county_spatial_clipped_total_km':sp_total,
 'county_tagged_clipped_positive_feature_count':tag_rows,'county_tagged_clipped_total_km':tag_total,
 'county_clipped_spatial_geodesic_km':geod_km,
 'tract_count':len(tracts),'tract_sum_km':tract_sum,'difference_tract_sum_vs_spatial_county_km':tract_sum-sp_total,
 'difference_tract_sum_vs_spatial_county_pct':(tract_sum/sp_total-1)*100 if sp_total else None,
 'county_area_km2':county_area/1e6,'tract_clipped_area_sum_km2':tract_area_sum/1e6,'tract_union_area_km2':tract_union_area/1e6,
 'tract_overlap_excess_area_km2':(tract_area_sum-tract_union_area)/1e6,'tract_union_minus_county_area_km2':(tract_union_area-county_area)/1e6,
 'tract_zero_length_count':int((tract_df.road_length_km==0).sum()),
 'runtime_seconds':time.time()-t0,
 'tract_top10':tract_df.sort_values('road_length_km',ascending=False).head(10).to_dict('records'),
 'tract_account_sum_check_km':float(tract_df.road_length_km.sum()),
 'software':{'geopandas':gpd.__version__,'shapely':shapely.__version__,'pyproj':__import__('pyproj').__version__}
}
(ws/'analysis_summary.json').write_text(json.dumps(summary,indent=2))
print(json.dumps(summary,indent=2)[:12000])