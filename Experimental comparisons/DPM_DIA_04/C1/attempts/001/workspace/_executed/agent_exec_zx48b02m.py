import geopandas as gpd, os, pandas as pd
base=os.environ['AGENT_DATA_DIR']; c=gpd.read_file(base+'/counties.geojson',where="GEOID='42027'"); cg=c.geometry.iloc[0]
r=gpd.read_file(base+'/roads_pa.gpkg',mask=cg); r=r[r.geometry.intersects(cg)].copy()
print('county geoid dist',r.county_geoid.value_counts(dropna=False).head(20).to_dict())
print('missing counts',r[['LINEARID','FULLNAME','RTTYP','MTFCC','state_code','county_geoid']].isna().sum().to_dict())
print('blank strings',{x:int(r[x].fillna('').str.strip().eq('').sum()) for x in ['LINEARID','FULLNAME','RTTYP','MTFCC','state_code','county_geoid']})
print('unique names',r.FULLNAME.nunique(dropna=False),'repeated names groups',int((r.groupby('FULLNAME').size()>1).sum()))
print('geom validity',r.geometry.is_valid.value_counts().to_dict(),'empty',r.geometry.is_empty.sum())
print('exact dup geom',r.geometry.to_wkb().duplicated().sum())
