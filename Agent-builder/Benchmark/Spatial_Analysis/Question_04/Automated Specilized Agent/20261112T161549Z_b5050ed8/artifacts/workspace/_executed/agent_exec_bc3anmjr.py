import os, geopandas as gpd, pandas as pd, numpy as np
from shapely.geometry import Point
base=os.environ['AGENT_DATA_DIR']
a=gpd.read_file(os.path.join(base,'school_summary_a.gpkg')); b=gpd.read_file(os.path.join(base,'school_summary_b.gpkg')); n=gpd.read_file(os.path.join(base,'nta_brooklyn.gpkg')); s=gpd.read_file(os.path.join(base,'schools_brooklyn.gpkg'))
print('records schools',len(s),'unique ATS',s.ATS.nunique(),'missing ATS',s.ATS.isna().sum(),'missing geom',s.geometry.isna().sum(),'geom types',s.geom_type.value_counts().to_dict())
print('summary row counts / ids unique',len(a),a.nta2020.nunique(),len(b),b.nta2020.nunique(),'nta',len(n),n.nta2020.nunique())
d=a[['nta2020','school_count']].merge(b[['nta2020','school_count']],on='nta2020',suffixes=('_a','_b')).merge(n[['nta2020','ntaname']],on='nta2020')
d['diff_b_a']=d.school_count_b-d.school_count_a
print('counts A B sum, diff dist',a.school_count.sum(),b.school_count.sum(),d.diff_b_a.value_counts().sort_index().to_dict())
print('n unique diffs', (d.diff_b_a!=0).sum(),'all?')
print(d.to_string(index=False))
