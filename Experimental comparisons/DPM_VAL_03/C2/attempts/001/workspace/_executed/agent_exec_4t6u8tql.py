import os,pandas as pd,geopandas as gpd
from pathlib import Path
root=Path(os.environ['AGENT_DATA_DIR']); w=Path(os.environ['AGENT_WORKSPACE'])
a=pd.read_csv(root/'hospitals.csv',low_memory=False); a=a[(a.state=='AZ')&(a.county=='Pima')&(a.county_fips==4019)&(a.status=='OPEN')]
b=gpd.read_file(w/'validated_facilities.gpkg')
print(a.dtypes.to_dict()); print(b.dtypes.astype(str).to_dict())
print('layers',gpd.list_layers(w/'validated_facilities.gpkg').to_dict('records'))
print('files',[(x.name,x.stat().st_size) for x in w.iterdir() if x.is_file() and x.name in ['analysis.py','validated_facilities.gpkg','validation.csv','decision_note.md']])
print((w/'decision_note.md').read_text())