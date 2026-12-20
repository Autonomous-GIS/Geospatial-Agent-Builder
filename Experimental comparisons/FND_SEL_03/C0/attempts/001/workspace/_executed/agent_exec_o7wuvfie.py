import geopandas as gpd,pandas as pd, numpy as np, os
from shapely.ops import unary_union
from shapely.geometry import Point
p=os.environ['AGENT_DATA_DIR']; out=os.environ['AGENT_WORKSPACE']
county=gpd.read_file(p+'/counties.geojson'); county=county[county.GEOID.astype(str)=='42027'].to_crs(26918).geometry.iloc[0]
h=pd.read_csv(p+'/hospitals.csv'); h=h[(h.status.astype(str).str.upper()=='OPEN') & h.latitude.notna() & h.longitude.notna()].copy()
hg=gpd.GeoDataFrame(h,geometry=gpd.points_from_xy(h.longitude,h.latitude),crs=4326).to_crs(26918); hg['dist_county_m']=hg.geometry.distance(county)
use=hg[hg.dist_county_m<=10000].copy(); use['buffer_geom']=use.geometry.buffer(10000)
cover=unary_union(use.buffer_geom.tolist()).intersection(county)
tracts=gpd.read_file(p+'/tracts_pa.gpkg'); tr=tracts[tracts.GEOID.astype(str).str.startswith('42027')].to_crs(26918).copy()
acs=pd.read_csv(p+'/acs_pa.csv',dtype={'GEOID':str}); acs['GEOID']=acs.GEOID.str.zfill(11); tr['GEOID']=tr.GEOID.astype(str).str.zfill(11); tr=tr.merge(acs[['GEOID','total_population_est']],on='GEOID',how='left')
print('tracts',len(tr),'null pop',tr.total_population_est.isna().sum(),'pop',tr.total_population_est.sum(),'acs',acs[acs.GEOID.str.startswith('42027')].total_population_est.sum())
# clip polygons to county (should be interior), compute
tr['geom_area']=tr.geometry.area
tr['covered_geom']=tr.geometry.intersection(cover)
tr['covered_area']=tr.covered_geom.area
tr['cover_frac']=(tr.covered_area/tr.geom_area).clip(0,1)
tr['pop_lower']=np.where(tr.cover_frac>=1-1e-8,tr.total_population_est,0)
tr['pop_upper']=np.where(tr.cover_frac>1e-10,tr.total_population_est,0)
tr['pop_point']=tr.total_population_est*tr.cover_frac
print('totals lower upper point',tr[['pop_lower','pop_upper','pop_point']].sum().to_dict())
print('covered tracts',sum(tr.cover_frac>0),'full',sum(tr.cover_frac>=1-1e-8),'coverage frac range',tr.cover_frac[tr.cover_frac>0].describe().to_dict())
print(tr.loc[tr.cover_frac>0,['GEOID','NAMELSAD','total_population_est','cover_frac','pop_point']].to_string(index=False))
