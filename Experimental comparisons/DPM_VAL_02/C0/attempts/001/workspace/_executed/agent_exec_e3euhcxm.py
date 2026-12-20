import geopandas as gpd, pandas as pd, os
D=os.environ['AGENT_DATA_DIR']; h=pd.read_csv(D+'/hospitals.csv'); tx=h[h.state.eq('TX')].copy(); counties=gpd.read_file(D+'/counties.geojson'); counties=counties[counties.STATEFP=='48'].copy()
tx['longitude']=pd.to_numeric(tx.longitude); tx['latitude']=pd.to_numeric(tx.latitude)
pts=gpd.GeoDataFrame(tx,geometry=gpd.points_from_xy(tx.longitude,tx.latitude),crs='EPSG:4326')
joined=gpd.sjoin(pts,counties[['GEOID','NAME','geometry']],how='left',predicate='within')
print('within',len(joined),joined.GEOID.notna().sum(), 'multiple',joined.index.value_counts().gt(1).sum())
print('unmatched rows',joined.GEOID.isna().sum()); print(joined[joined.GEOID.isna()][['hospital_id','latitude','longitude']].head(20).to_string(index=False))
# intersects check
j2=gpd.sjoin(pts,counties[['GEOID','NAME','geometry']],how='left',predicate='intersects'); print('intersects',j2.GEOID.notna().sum(),'multi',j2.index.value_counts().gt(1).sum())
