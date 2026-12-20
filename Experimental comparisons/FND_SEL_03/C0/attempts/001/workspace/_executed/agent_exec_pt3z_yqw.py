import geopandas as gpd, pandas as pd, numpy as np, os
from shapely.ops import unary_union
from shapely.geometry import mapping
p=os.environ['AGENT_DATA_DIR']; out=os.environ['AGENT_WORKSPACE']; os.makedirs(out,exist_ok=True)
# county
co=gpd.read_file(p+'/counties.geojson'); co=co[co.GEOID.astype(str)=='42027'].to_crs(26918).copy(); county_geom=co.geometry.iloc[0]
# open facilities across full input; projected distance to county; include any type with center within <=10km
h=pd.read_csv(p+'/hospitals.csv'); h=h[(h.status.astype(str).str.upper()=='OPEN') & h.latitude.notna() & h.longitude.notna()].copy()
hg=gpd.GeoDataFrame(h,geometry=gpd.points_from_xy(h.longitude,h.latitude),crs=4326).to_crs(26918)
hg['dist_to_county_m']=hg.geometry.distance(county_geom)
use=hg[hg.dist_to_county_m<=10000].copy().reset_index(drop=True)
# Buffer all selected locations then union and clip to Centre County
buffers=use.copy(); buffers['geometry']=buffers.geometry.buffer(10000)
coverage_geom=unary_union(buffers.geometry.tolist()).intersection(county_geom)
# Tract geoms + ACS estimates
tr=gpd.read_file(p+'/tracts_pa.gpkg'); tr=tr[tr.GEOID.astype(str).str.startswith('42027')].to_crs(26918).copy()
acs=pd.read_csv(p+'/acs_pa.csv',dtype={'GEOID':str}); acs['GEOID']=acs.GEOID.str.zfill(11); tr['GEOID']=tr.GEOID.astype(str).str.zfill(11)
tr=tr.merge(acs[['GEOID','total_population_est']],on='GEOID',how='left',validate='one_to_one')
tr['tract_area_m2']=tr.geometry.area
tr['covered_area_m2']=tr.geometry.intersection(coverage_geom).area
tr['coverage_fraction']=(tr.covered_area_m2/tr.tract_area_m2).clip(0,1)
tr['pop_est']=tr.total_population_est.astype(float)
tr['lower_pop']=np.where(tr.coverage_fraction>=1-1e-8,tr.pop_est,0.0)
tr['upper_pop']=np.where(tr.coverage_fraction>1e-10,tr.pop_est,0.0)
tr['point_pop']=tr.pop_est*tr.coverage_fraction
county_pop=tr.pop_est.sum(); low=tr.lower_pop.sum(); high=tr.upper_pop.sum(); point=tr.point_pop.sum()
assert len(use)==4 and tr.pop_est.notna().all()
# Summary estimates, count rounding to whole persons but retain method / share
rows=[]
for label,val,definition in [
 ('lower_bound',low,'Sum populations of Centre County tracts wholly covered (>=99.999999% of tract area); zero for partial tracts.'),
 ('point_estimate',point,'Area-weighted allocation: tract ACS population multiplied by share of tract polygon area covered; assumes uniform population density within each tract.'),
 ('upper_bound',high,'Sum populations of all Centre County tracts with any non-negligible covered area (>1e-10 of tract area); full tract population counted.'),
]:
 rows.append({'estimate_type':label,'residents':int(round(val)),'county_population_est':int(round(county_pop)),'share_of_county_population':val/county_pop,'covered_open_hospitals':len(use),'buffer_radius_km':10,'definition':definition})
pd.DataFrame(rows).to_csv(out+'/population_reach.csv',index=False)
# layers
co=co[['GEOID','NAME','geometry']].copy(); co['county_pop_est']=county_pop
hospital_cols=['hospital_id','name','state','county','type','status','beds','latitude','longitude','dist_to_county_m','geometry']
hosp_layer=use[hospital_cols].copy()
buf_layer=buffers[['hospital_id','name','state','county','type','status','dist_to_county_m','geometry']].copy()
coverage_layer=gpd.GeoDataFrame([{'county_geoid':'42027','radius_km':10,'hospital_count':len(use),'geometry':coverage_geom}],crs=26918)
tract_layer=tr[['GEOID','NAMELSAD','pop_est','coverage_fraction','covered_area_m2','tract_area_m2','lower_pop','point_pop','upper_pop','geometry']].copy()
path=out+'/coverage.gpkg'
if os.path.exists(path): os.remove(path)
co.to_file(path,layer='centre_county',driver='GPKG')
hosp_layer.to_file(path,layer='open_hospitals_used',driver='GPKG')
buf_layer.to_file(path,layer='hospital_buffers_10km',driver='GPKG')
coverage_layer.to_file(path,layer='coverage_within_centre',driver='GPKG')
tract_layer.to_file(path,layer='centre_tract_reach',driver='GPKG')
print('wrote',out)
print('estimates',round(low),round(point),round(high),'pop',county_pop,'shares',low/county_pop,point/county_pop,high/county_pop)
print('coverage km2',coverage_geom.area/1e6,'tracts full',sum(tr.coverage_fraction>=1-1e-8),'partial touched',sum((tr.coverage_fraction>1e-10)&(tr.coverage_fraction<1-1e-8)),'none',sum(tr.coverage_fraction<=1e-10))
print('hospitals',use[['hospital_id','name','county','type','dist_to_county_m']].to_dict('records'))
print('files',[(f,os.path.getsize(out+'/'+f)) for f in os.listdir(out) if f in ['population_reach.csv','coverage.gpkg']])