import os, json, subprocess, sys, xml.etree.ElementTree as ET
from pathlib import Path
import pandas as pd, geopandas as gpd, numpy as np, pytest, shapely, pyproj
w=Path(os.environ['AGENT_WORKSPACE']); d=Path(os.environ['AGENT_DATA_DIR'])
a=pd.read_csv(d/'acs_pa.csv',dtype={'GEOID':'string','state':'string','county':'string','tract':'string'})
g=gpd.read_file(d/'tracts_pa.gpkg')
# pytest junit from run
root=ET.parse(w/'pytest-results.xml').getroot()
cases=[]
for tc in root.iter('testcase'):
 status='passed' if not list(tc) else ('skipped' if tc.find('skipped') is not None else 'failed')
 entry={'name':tc.attrib.get('name'), 'classname':tc.attrib.get('classname'), 'status':status,'time_seconds':float(tc.attrib.get('time',0))}
 if status=='failed':
  el=tc.find('failure'); entry['failure']=el.attrib.get('message') if el is not None else 'failure'
 cases.append(entry)
print('cases',cases)
print('zero land',g.loc[g.ALAND.eq(0),['GEOID','NAME','COUNTYFP','AWATER']].to_dict('records'))
print('counties',g.COUNTYFP.nunique(),'missing incomes',a.median_household_income_usd_est.isna().sum())
print('bounds',g.total_bounds.tolist())
print('value ranges',{col:{'min':float(a[col].min()),'max':float(a[col].max()),'null_count':int(a[col].isna().sum())} for col in ['total_population_est','median_household_income_usd_est','poverty_universe_est','below_poverty_est']})