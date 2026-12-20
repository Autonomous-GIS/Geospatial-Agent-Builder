import os,json,pandas as pd, geopandas as gpd, numpy as np
from pathlib import Path
w=Path(os.environ['AGENT_WORKSPACE']); r=Path(os.environ['AGENT_DATA_DIR'])
d=pd.read_csv(w/'fl_evidence_coverage.csv'); txt=(w/'inference_assessment.md').read_text()
print('CSV header',d.columns.tolist())
print(d.head(2).to_string(index=False))
print('report excerpt/results:',txt[txt.index('| PM period'):txt.index('## Coverage')])
print('state next',json.loads((w/'skill_task_state.json').read_text())['next_action'])
# source key and county totals checks
p=pd.read_csv(r/'pm25_daily.csv',parse_dates=['date_local']); a=pd.read_csv(r/'acs_fl.csv'); c=gpd.read_file(r/'counties.geojson'); t=gpd.read_file(r/'tracts_fl.gpkg')
print('source rows',len(p),len(a),len(c),len(t),'PM date/unit',p.date_local.min(),p.date_local.max(),p.units.unique(),'ACS states',a.state.unique())
print('county rows/key duplicates',len(d),d.county_fips.duplicated().sum(),'geoid sample',d.county_geoid.head().tolist())
print('all main means units/values',d[['block24_site_equal_mean_ug_m3_2023','block24_site_equal_mean_ug_m3_2024']].describe().to_dict())
