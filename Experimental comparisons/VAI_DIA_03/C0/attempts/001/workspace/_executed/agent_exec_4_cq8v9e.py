import geopandas as gpd,os
from shapely.ops import unary_union
root=os.environ['AGENT_DATA_DIR']; c=gpd.read_file(os.path.join(root,'counties.geojson'));t=gpd.read_file(os.path.join(root,'tracts_fl.gpkg')); c=c[c.GEOID=='12086'];t=t[(t.STATEFP=='12')&(t.COUNTYFP=='086')].copy();cp=c.to_crs(5070).geometry.iloc[0];t=t.to_crs(5070)
for prefix in ['12086','1208698','1208699','120860']:
 sub=t[t.GEOID.str.startswith(prefix)]; u=unary_union(list(sub.geometry)); print(prefix,len(sub),'union km2',u.area/1e6,'in',u.intersection(cp).area/1e6,'out',u.difference(cp).area/1e6,'all-area outside%',u.difference(cp).area/u.area*100)
print('tracts fully outside',sum(t.geometry.apply(lambda g:g.intersection(cp).area<1)), 'partial',sum(t.geometry.apply(lambda g:g.difference(cp).area>1000)))
# inspect biggest outlier geometry bbox in lonlat and attributes
s=t.sort_values('geometry',key=lambda x:x.apply(lambda g:g.difference(cp).area),ascending=False).head(10)
print(s[['GEOID','NAME','ALAND','AWATER']].assign(area_km=s.geometry.area/1e6,out_km=s.geometry.apply(lambda g:g.difference(cp).area/1e6)).to_string(index=False))