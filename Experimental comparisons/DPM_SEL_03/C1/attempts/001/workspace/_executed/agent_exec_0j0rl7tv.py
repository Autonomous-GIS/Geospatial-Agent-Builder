import geopandas as gpd, os, numpy as np, pandas as pd, time
base=os.environ['AGENT_DATA_DIR']; roads=gpd.read_file(os.path.join(base,'roads_pa.gpkg')); counties=gpd.read_file(os.path.join(base,'counties.geojson'))
county=counties.loc[counties.GEOID=='42027'].to_crs(roads.crs).geometry.iloc[0]
sp=roads.sindex; candidate=np.asarray(list(sp.query(county,predicate='intersects')),dtype=int); spatial=np.zeros(len(roads),dtype=bool); spatial[candidate]=True
code=roads.county_geoid.eq('42027').to_numpy()
print('spatial',spatial.sum(),'code',code.sum(),'both',(code&spatial).sum(),'code_only',(code&~spatial).sum(),'spatial_only',(~code&spatial).sum(),'disagree',(code^spatial).sum(),'neither',(~code&~spatial).sum(),'candidate',len(candidate))
print('dupe linearid rows',roads.LINEARID.duplicated().sum(),'uniq selected',roads.loc[spatial,'LINEARID'].nunique())
proj=roads.to_crs('EPSG:26918'); poly=gpd.GeoSeries([county],crs=roads.crs).to_crs('EPSG:26918').iloc[0]
# all line intersection length for features touching, calculate spatially selected and code selection
length_m=proj.geometry.length.to_numpy()
clipped_m=np.zeros(len(roads));
for i in candidate:
    clipped_m[i]=proj.geometry.iloc[i].intersection(poly).length
print('whole len km code',length_m[code].sum()/1000,'spatial',length_m[spatial].sum()/1000,'clipped all candidates',clipped_m.sum()/1000,'positive clipped features',(clipped_m>1e-8).sum(),'spatial zero length',((clipped_m<=1e-8)&spatial).sum())
print('clipped by code',clipped_m[code].sum()/1000,'code beyond target whole diff km',(length_m[code]-clipped_m[code]).sum()/1000)
print('disagreement codeonly',np.sum(clipped_m[code&~spatial]), 'spatial only clipped len km', clipped_m[~code&spatial].sum()/1000)
