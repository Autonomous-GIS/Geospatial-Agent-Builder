import os,pathlib,pandas as pd,geopandas as gpd
from shapely.ops import unary_union
b=pathlib.Path(os.environ['AGENT_DATA_DIR']); t=gpd.read_file(b/'tracts_pa.gpkg'); t['GEOID']=t.GEOID.astype(str).str.zfill(11); a=pd.read_csv(b/'acs_pa.csv',dtype={'GEOID':'string'}); a['GEOID']=a.GEOID.str.zfill(11); t=t.merge(a[['GEOID','total_population_est']],on='GEOID',validate='one_to_one'); ct=t[t.GEOID.str.startswith('42027')].to_crs(32618)
h=pd.read_csv(b/'hospitals.csv',dtype={'hospital_id':'string'}); h=h[h.status.eq('OPEN')]; hg=gpd.GeoDataFrame(h,geometry=gpd.points_from_xy(h.longitude,h.latitude),crs=4326).to_crs(32618); tu=unary_union(list(ct.geometry)); sites=hg[hg.geometry.distance(tu)<=10000]
union=unary_union([p.buffer(10000,quad_segs=64) for p in sites.geometry]);
vals=[]
for r in ct.itertuples():
 i=r.geometry.intersection(union); aa=i.area; a0=r.geometry.area; p=float(r.total_population_est); vals.append((p*aa/a0,p if r.geometry.difference(union).area<=1 else 0,p if aa>1 else 0,aa/a0))
print('facilities',len(sites),'point/lower/upper',tuple(sum(x[j] for x in vals) for j in range(3)),'covered fraction area km2',tu.intersection(union).area/1e6)
print('states counties',sites[['state','county','county_fips']].to_dict('records'))
