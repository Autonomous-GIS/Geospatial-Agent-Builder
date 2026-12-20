import geopandas as gpd,os
D=os.environ['AGENT_DATA_DIR']; r=gpd.read_file(D+'/roads_az.gpkg',layer='roads',columns=['LINEARID','FULLNAME','RTTYP','MTFCC','county_geoid'])
c=gpd.read_file(D+'/counties.geojson'); p=c[c.GEOID.astype(str).isin(['04013'])].geometry.iloc[0]
x=gpd.clip(r.iloc[r.sindex.query(p,predicate='intersects')],gpd.GeoDataFrame(geometry=[p],crs=c.crs))
x['wkb']=x.geometry.to_wkb(); du=x[x.wkb.duplicated(keep=False)].sort_values('wkb')
print(du[['LINEARID','FULLNAME','RTTYP','MTFCC','county_geoid']].head(20).to_string(index=False))
print('dup groups',du.wkb.nunique(),'of rows',len(du))