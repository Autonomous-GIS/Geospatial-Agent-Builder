import geopandas as gpd, pandas as pd, numpy as np, os
from shapely.ops import unary_union
p=os.environ['AGENT_DATA_DIR']; t=gpd.read_file(os.path.join(p,'tracts_az.gpkg'));r=gpd.read_file(os.path.join(p,'roads_az.gpkg'))
t=t[(t.STATEFP=='04')&(t.COUNTYFP=='005')].to_crs('EPSG:26912').reset_index(drop=True)
r=r[r.county_geoid=='04005'].to_crs('EPSG:26912').reset_index(drop=True)
county=unary_union(t.geometry.values); union_b=unary_union(t.geometry.boundary.values); inner=union_b.difference(county.boundary)
network=unary_union(r.geometry.values).intersection(county)
print('county unique network km',network.length/1000,'source length km',r.length.sum()/1000,'internal road boundary km',network.intersection(inner).length/1000)
rows=[]
for _,tr in t.iterrows():
    # unique network line length within tract; remove half of road segments along internal boundaries
    raw=network.intersection(tr.geometry).length
    bd=network.intersection(tr.geometry.boundary.intersection(inner)).length
    rows.append({'GEOID':tr.GEOID,'NAME':tr.NAME,'ALAND':tr.ALAND,'land_km2':tr.ALAND/1e6,
                 'mapped_line_km':(raw-.5*bd)/1000,'boundary_line_km':bd/1000,'clip_km':raw/1000})
d=pd.DataFrame(rows).set_index('GEOID');d['density']=d.mapped_line_km/d.land_km2
print('sum corrected',d.mapped_line_km.sum(),'clip sum',d.clip_km.sum(),'difference clip - network',d.clip_km.sum()-network.length/1000)
print('boundary corrected total difference', d.clip_km.sum()-d.boundary_line_km.sum()/2)
print(d.sort_values('density',ascending=False)[['NAME','mapped_line_km','land_km2','density']].head(6).round(2).to_string())
print(d.sort_values('mapped_line_km',ascending=False)[['NAME','mapped_line_km','land_km2','density']].head(6).round(2).to_string())
print('spearman',d.mapped_line_km.corr(d.density,method='spearman'))
print('quantiles density',d.density.quantile(np.linspace(0,1,6)).values)
print('quantiles km',d.mapped_line_km.quantile(np.linspace(0,1,6)).values)
print('median, county density',d.density.median(),d.mapped_line_km.sum()/d.land_km2.sum())
print('high tracts centroid coordinates')
print(t[t.GEOID.isin(d.sort_values('density',ascending=False).head(8).index)][['GEOID','NAME','INTPTLAT','INTPTLON']].to_string(index=False))
