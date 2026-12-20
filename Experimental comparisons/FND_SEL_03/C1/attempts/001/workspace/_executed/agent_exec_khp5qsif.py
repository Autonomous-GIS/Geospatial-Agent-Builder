import os, geopandas as gpd, pandas as pd
W=os.environ['AGENT_WORKSPACE']; gp=os.path.join(W,'coverage.gpkg')
# Independent reopen checks
layers=gpd.list_layers(gp)['name'].tolist()
tracts=gpd.read_file(gp,layer='centre_tracts')
hosp=gpd.read_file(gp,layer='nearby_open_hospitals')
cover=gpd.read_file(gp,layer='coverage_union')
assert set(layers)=={'centre_tracts','nearby_open_hospitals','facility_buffers_10km','county_boundary','coverage_union'}
assert len(tracts)==41 and len(hosp)==4 and len(cover)==1
assert tracts.crs.to_epsg()==5070 and hosp.crs.to_epsg()==5070
assert tracts.geometry.is_valid.all() and cover.geometry.is_valid.all()
assert abs(tracts.pop_point_est.sum()-115932.8156578)<.01
assert tracts.pop_lower_bound.sum()<=tracts.pop_point_est.sum()<=tracts.pop_upper_bound.sum()
print('validated layers',layers,'tract pop',tracts.pop_est.sum(),'point',tracts.pop_point_est.sum(),'bounds',tracts.pop_lower_bound.sum(),tracts.pop_upper_bound.sum())
print(hosp[['hospital_id','type','county','state','outside_centre_county']].to_string(index=False))