import geopandas as gpd, pandas as pd, numpy as np, os, shapely, time
root=os.environ['AGENT_DATA_DIR']; out=os.environ['AGENT_WORKSPACE']
county=gpd.read_file(os.path.join(root,'counties.geojson'),where="GEOID='53033'").to_crs(32610)
tracts=gpd.read_file(os.path.join(root,'tracts_wa.gpkg'),layer='tracts',where="STATEFP='53' AND COUNTYFP='033'").to_crs(32610)
roads=gpd.read_file(os.path.join(root,'roads_wa.gpkg'),layer='roads',columns=['LINEARID','FULLNAME','RTTYP','MTFCC','county_geoid'])
selcodes=['S1100','S1200','S1400','S1500','S1630','S1640','S1730','S1740','S1750','S1780','S1710','S1720','S1820']
print('county records/tracts',len(county),len(tracts),'roads',len(roads));print(roads[roads.county_geoid=='53033'].MTFCC.value_counts().to_dict())
roads=roads[roads.MTFCC.isin(selcodes)].copy().to_crs(32610)
print('selected counts',roads.MTFCC.value_counts().to_dict())
union=county.geometry.union_all()
# county attribute lengths un-clipped, versus spatially clipped
coded=roads[roads.county_geoid=='53033'].copy()
coded['len_m']=coded.geometry.length
clip=roads.copy(); clip.geometry=clip.geometry.intersection(union); clip=clip[~clip.geometry.is_empty & clip.geometry.notna()].copy(); clip['len_m']=clip.geometry.length
clip=clip[clip.len_m>0]
print('county-tag selected count',len(coded),'length mi',coded.len_m.sum()/1609.344)
print('spatial clip count',len(clip),'length mi',clip.len_m.sum()/1609.344,'difference',clip.len_m.sum()/coded.len_m.sum()-1)
print('clipped by code mi',clip.groupby('MTFCC').len_m.sum().div(1609.344).round(3).to_dict())
# tract overlap via overlay
start=time.time()
tr=tracts[['GEOID','geometry']].copy()
ov=gpd.overlay(clip[['LINEARID','MTFCC','geometry']],tr,how='intersection',keep_geom_type=False)
print('overlay',len(ov),'time',time.time()-start,'types',ov.geom_type.value_counts().to_dict())
ov=ov[ov.geom_type.isin(['LineString','MultiLineString'])].copy()
ov['len_m']=ov.geometry.length
print('tract aggregate',ov.len_m.sum()/1609.344,'over county clip',ov.len_m.sum()/clip.len_m.sum()-1,'zero',sum(ov.len_m==0))
