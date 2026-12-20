import os, pathlib, pandas as pd, geopandas as gpd, numpy as np, json
root=pathlib.Path(os.environ['AGENT_DATA_DIR'])
acs=pd.read_csv(root/'acs_pa.csv', dtype=str, keep_default_na=False)
gdf=gpd.read_file(root/'tracts_pa.gpkg', layer='tracts')
print('shapes',len(acs),len(gdf),'crs',gdf.crs,'bounds',gdf.total_bounds.tolist())
print('acs null-ish', {c:int((acs[c].str.strip()=='').sum()) for c in acs})
print('geo columns',gdf.columns.tolist())
for c in ['GEOID','STATEFP','COUNTYFP','TRACTCE','GEOIDFQ','INTPTLAT','INTPTLON','ALAND','AWATER']:
 s=gdf[c].astype(str); print(c,'nunique',s.nunique(),'sample',s.head(3).tolist(),'blank',int((s.str.strip()=='').sum()))
print('geom',gdf.geometry.geom_type.value_counts().to_dict(),'null',int(gdf.geometry.isna().sum()),'empty',int(gdf.geometry.is_empty.sum()),'valid',int(gdf.geometry.is_valid.sum()),'invalid',int((~gdf.geometry.is_valid).sum()))
print('acs dups',acs.GEOID.duplicated().sum(),'gis dups',gdf.GEOID.duplicated().sum())
a=set(acs.GEOID); b=set(gdf.GEOID.astype(str)); print('id mismatch',len(a-b),len(b-a),list(a-b)[:10],list(b-a)[:10])
print('acs code errors')
for col in ['state','county','tract','GEOID']:
 print(col,acs[col].str.len().value_counts().to_dict(),acs[col].head().tolist())
print('numeric summaries')
for c in ['total_population_est','median_household_income_usd_est','poverty_universe_est','below_poverty_est']:
 x=pd.to_numeric(acs[c],errors='coerce'); print(c,'null',int(x.isna().sum()),'minmax',x.min(),x.max(),'bad parse',int(x.isna().sum()))
# geospatial positional point controls
from shapely.geometry import Point
lat=pd.to_numeric(gdf.INTPTLAT,errors='coerce'); lon=pd.to_numeric(gdf.INTPTLON,errors='coerce')
pts=gpd.GeoSeries([Point(x,y) for x,y in zip(lon,lat)],crs=4326).to_crs(gdf.crs)
inside=[geom.covers(pt) if geom is not None and pt is not None else False for geom,pt in zip(gdf.geometry,pts)]
print('intpt covered',sum(inside),'/',len(inside),'bounds lat',lat.min(),lat.max(),'lon',lon.min(),lon.max())