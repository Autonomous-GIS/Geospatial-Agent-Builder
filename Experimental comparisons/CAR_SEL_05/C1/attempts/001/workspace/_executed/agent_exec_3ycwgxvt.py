import os,pathlib,geopandas as gpd,pandas as pd,numpy as np,shapely,time
D=pathlib.Path(os.environ['AGENT_DATA_DIR']); c=gpd.read_file(D/'counties.geojson'); c=c[c.STATEFP.eq('04')].copy(); c['GEOID']=c.GEOID.astype(str).str.zfill(5); c=c.to_crs('EPSG:5070').reset_index(drop=True)
r=gpd.read_file(D/'roads_az.gpkg',engine='pyogrio').to_crs('EPSG:5070').reset_index(drop=True)
t=time.time(); joined=gpd.sjoin(r[['geometry']], c[['GEOID','geometry']], how='inner',predicate='intersects'); print('sjoin',len(joined),'seconds',time.time()-t,'unique features',joined.index.nunique())
t=time.time(); left=joined.geometry.array; right=c.geometry.iloc[joined['index_right'].to_numpy()].array
inter=shapely.intersection(left,right); mi=shapely.length(inter)/1609.344
joined['clip_mi']=mi
print('intersect sec',time.time()-t,'sum assigned all',r.geometry.length.sum()/1609.344,'sum clipped',np.nansum(mi),'null',pd.Series(mi).isna().sum())
calc=joined.groupby('GEOID').clip_mi.sum()
# assigned source metrics compare
r['mi']=r.geometry.length/1609.344; src=r.groupby('county_geoid').mi.sum()
comp=pd.DataFrame({'clip':calc,'attr':src}); comp['diff']=comp.clip-comp.attr
print(comp.round(1).to_string()); print('absolute net diff total mi',comp['diff'].abs().sum(),'signed',comp['diff'].sum())
