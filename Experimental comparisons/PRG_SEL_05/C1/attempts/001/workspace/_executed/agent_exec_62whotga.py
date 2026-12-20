import geopandas as gpd, os, time
D=os.environ['AGENT_DATA_DIR']
for f,l in [('tracts_wa.gpkg','tracts'),('roads_wa.gpkg','roads')]:
 t=time.time(); df=gpd.read_file(os.path.join(D,f),layer=l); print(f,len(df),df.crs,df.geom_type.value_counts().to_dict(),'secs',round(time.time()-t,1)); print(df.columns.tolist())
 if 'COUNTYFP' in df: print('King tracts',sum(df.COUNTYFP=='033'))
 if 'county_geoid' in df: print('King roads',sum(df.county_geoid=='53033')); print(df.county_geoid.value_counts().head())