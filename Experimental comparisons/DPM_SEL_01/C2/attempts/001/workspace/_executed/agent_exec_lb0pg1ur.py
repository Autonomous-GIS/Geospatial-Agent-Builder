import os,pathlib,geopandas as gpd,pandas as pd,numpy as np,json
w=pathlib.Path(os.environ['AGENT_WORKSPACE']); h=gpd.read_file(w/'az_hospitals.gpkg',layer='hospitals'); c=gpd.read_file(w/'az_hospitals.gpkg',layer='county_summary'); q=pd.read_csv(w/'import_checks.csv')
assert len(h)==144 and len(c)==15 and len(q)==1703
assert h.hospital_id.is_unique and h.geometry.geom_type.eq('Point').all() and h.geometry.is_valid.all() and not h.geometry.isna().any() and not h.geometry.is_empty.any()
assert c.geometry.is_valid.all() and int(c.hospital_records.sum())==len(h)
assert int(c.open_records.sum())==int(h.status.eq('OPEN').sum())==135
assert int(c.closed_records.sum())==int(h.status.eq('CLOSED').sum())==9
assert len(h.loc[~h.county_match])==2
assert np.allclose(h.geometry.x,h.longitude) and np.allclose(h.geometry.y,h.latitude)
assert h.crs.to_epsg()==4326 and c.crs.to_epsg()==4326
assert int(q.included_in_hospital_layer.sum())==144 and int((~q.included_in_hospital_layer).sum())==1559
for f in ['az_hospitals.gpkg','import_checks.csv','methods.md']:
 print(f,(w/f).stat().st_size)
print('FINAL PASS',{'point_features':len(h),'county_polygons':len(c),'audit_rows':len(q),'CRS':'EPSG:4326','county_summary_records':int(c.hospital_records.sum()),'mismatches':int((~h.county_match).sum())})