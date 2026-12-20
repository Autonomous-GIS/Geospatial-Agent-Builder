import os,pathlib,geopandas as gpd,pandas as pd,numpy as np,shapely
D=pathlib.Path(os.environ['AGENT_DATA_DIR']); c=gpd.read_file(D/'counties.geojson'); c=c[c.STATEFP.eq('04')].copy(); c['GEOID']=c.GEOID.astype(str).str.zfill(5); c=c.to_crs('EPSG:5070')
r=gpd.read_file(D/'roads_az.gpkg',engine='pyogrio').to_crs('EPSG:5070'); r['mi']=r.geometry.length/1609.344
mp=shapely.line_interpolate_point(r.geometry.array,0.5,normalized=True)
rp=gpd.GeoDataFrame({'row':np.arange(len(r)),'assigned':r.county_geoid},geometry=mp,crs=r.crs)
sj=gpd.sjoin(rp,c[['GEOID','geometry']],how='left',predicate='within')
# Only join one if multiple on boundaries, summarize rows
bad=~rp.apply(lambda x: c.set_index('GEOID').geometry[x['assigned']].covers(x.geometry),axis=1).values
# use within results for midpoint; classify key disagreement when single/any intersect
bad_idx=np.flatnonzero(bad)
print('all miles',r.mi.sum(),'bad midpoint miles',r.loc[bad,'mi'].sum(),'share',r.loc[bad,'mi'].sum()/r.mi.sum())
print('bad feature length quantiles',r.loc[bad,'mi'].describe(percentiles=[.5,.9,.99]).to_dict())
print('bad by assigned county miles');print(r.loc[bad].groupby('county_geoid').mi.sum().sort_values(ascending=False).round(1).to_dict())
print('sjoin results for flagged rows',sj[sj.row.isin(bad_idx)].groupby(['assigned','GEOID'],dropna=False).size().sort_values(ascending=False).head(20).to_dict())
print('rows sjoined same county/all',int((sj.GEOID==sj.assigned).sum()),'unmatched',sj.GEOID.isna().sum(),'joins',len(sj))