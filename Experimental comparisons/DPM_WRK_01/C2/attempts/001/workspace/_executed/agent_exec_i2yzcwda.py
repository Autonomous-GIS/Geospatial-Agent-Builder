import os, pandas as pd, geopandas as gpd, subprocess,sys
from pathlib import Path
ws=Path(os.environ['AGENT_WORKSPACE']); inp=Path(os.environ['AGENT_DATA_DIR'])
csv_path=ws/'tx_county_services.csv'; gpkg_path=ws/'tx_county_services.gpkg'
a=pd.read_csv(csv_path,dtype={'GEOID':str}); g=gpd.read_file(gpkg_path,layer='tx_county_services')
print('CSV',a.shape,'GPKG',g.shape,'crs',g.crs,'geomtypes',g.geom_type.value_counts().to_dict())
print('keys duplicate',a.GEOID.duplicated().sum(),g.GEOID.duplicated().sum(),'unmatched rows',a.isna().sum()[a.isna().sum()>0].to_dict())
print('zero county',int((a.hospital_count==0).sum()),'facility counties',int((a.hospital_count>0).sum()))
print('beds all/open',a.beds_reported_all_hospitals.sum(min_count=1),a.beds_reported_open_hospitals.sum(min_count=1),'staff missing total rows',a.staff_reporting_hospital_count.sum(),'trauma count open',a.trauma_level_recorded_open_count.sum())
print('hospital status',a[['hospital_count','open_hospital_count','closed_hospital_count','hospital_status_unknown_count']].sum().to_dict())
print('examples',a.sort_values('population_2024',ascending=False)[['GEOID','county_name','population_2024','hospital_count','open_hospital_count','beds_reported_open_hospitals']].head(3).to_dict('records'))
print('columns',list(a.columns))
# Check source totals and attribute/geometry parity across outputs
assert len(a)==254 and len(g)==254 and g.crs.to_epsg()==4326
assert a.GEOID.tolist()==g.GEOID.tolist()
assert a.population_2024.sum()==31290831
assert a.hospital_count.sum()==798 and a.open_hospital_count.sum()==739 and a.closed_hospital_count.sum()==59
assert a.hospital_status_unknown_count.sum()==0
assert a.staff_reporting_hospital_count.sum()==0
assert a.hospital_count.sum()==a.open_hospital_count.sum()+a.closed_hospital_count.sum()
# Re-run and compare deterministic tabular data values
before=a.copy()
p=subprocess.run([sys.executable,str(ws/'build_services.py'),'--input-dir',str(inp),'--output-dir',str(ws)],capture_output=True,text=True)
assert p.returncode==0,p.stderr
again=pd.read_csv(csv_path,dtype={'GEOID':str})
pd.testing.assert_frame_equal(before,again,check_dtype=False)
print('rebuild deterministic CSV: yes')