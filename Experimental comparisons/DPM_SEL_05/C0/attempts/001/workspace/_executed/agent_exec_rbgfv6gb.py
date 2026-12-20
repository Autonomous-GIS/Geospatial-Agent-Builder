import os,pandas as pd,geopandas as gpd,re
w=os.environ['AGENT_WORKSPACE']
o=pd.read_csv(w+'/observations.csv',dtype=str)
s=gpd.read_file(w+'/sites.gpkg',layer='sites')
c=pd.read_csv(w+'/county_comparison.csv')
n=open(w+'/decision_note.md').read()
print('obs',o.shape,'unique',o.observation_id.nunique(),'durations',o.sample_duration.value_counts().to_dict(),'geometry',s.geometry.notna().sum(),'crs',s.crs,'sites',len(s),'statuses',s.geo_status.value_counts().to_dict(),'county usable',o.county_comparison_usable.value_counts().to_dict())
print('comp rows',len(c),'eligible site sum',c.eligible_sites.sum(),'wordcount',len(re.findall(r"\b[\w'-]+\b",n)))
print('files',[(f,os.path.getsize(w+'/'+f)) for f in ['sites.gpkg','observations.csv','decision_note.md','analysis.py','county_comparison.csv']])
print('head comparison',c.head(2).to_string(index=False))