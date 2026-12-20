import geopandas as gpd,pandas as pd,os,json
p=os.environ['AGENT_DATA_DIR']; g=gpd.read_file(p+'/counties.geojson'); print(g.crs,g.columns)
counties=['Collin','Dallas','Denton','Ellis','Hunt','Johnson','Kaufman','Parker','Rockwall','Tarrant','Wise']; c=g[(g.STATEFP.astype(str)=='48') &g.NAME.isin(counties)].copy(); print(c[['NAME','GEOID']].sort_values('NAME').to_string(index=False))
d=pd.read_csv(p+'/hospitals.csv'); tx=d[d.state=='TX'].copy()
pts=gpd.GeoDataFrame(tx,geometry=gpd.points_from_xy(tx.longitude,tx.latitude),crs='EPSG:4326');
j=gpd.sjoin(pts,c[['NAME','GEOID','geometry']],predicate='within'); print('within',len(j),j.county.value_counts().to_dict()); print('county!=geometry', (j.county!=j.NAME).sum()); print(j[j.county!=j.NAME][['hospital_id','county','county_fips','NAME','GEOID','latitude','longitude']].to_string(index=False)); print('FIPS count',len(tx[tx.county_fips.isin([int(x) for x in c.GEOID])]))