import os, sys
sys.path.insert(0,os.environ['AGENT_WORKSPACE'])
import analysis
county,hosp=analysis.load_inputs(os.environ['AGENT_DATA_DIR'])
import geopandas as gpd
metric_county=county.to_crs(analysis.ANALYSIS_CRS).geometry.union_all()
h=hosp.to_crs(analysis.ANALYSIS_CRS)
h=h[h.status.str.upper().eq('OPEN')]
for d in [5000,10000]:
 near=h[h.geometry.distance(metric_county)<=d]
 print('distance',d,'count',len(near),'county attribute not Pima',int((near.county.str.upper()!='PIMA').sum()),'by state/county',near.groupby(['state','county']).size().to_dict())
 print(near[['name','state','county','hospital_id']].to_string(index=False))
print('county area km2',metric_county.area/1e6)
print(open(os.path.join(os.environ['AGENT_WORKSPACE'],'results.csv')).read())