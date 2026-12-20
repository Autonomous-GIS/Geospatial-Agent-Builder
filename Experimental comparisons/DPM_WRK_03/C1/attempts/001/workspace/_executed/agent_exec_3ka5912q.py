import pandas as pd, geopandas as gpd, os
from pathlib import Path
ws=Path(os.environ['AGENT_WORKSPACE']); a=pd.read_csv(ws/'audit.csv'); g=gpd.read_file(ws/'facilities.gpkg')
print('audit',a.shape,'selected',len(g),'status',g.status_recorded.value_counts().to_dict())
print('types',g.facility_type.value_counts().to_dict(),'beds sum',g.bed_capacity.sum(),'minmax',g.bed_capacity.min(),g.bed_capacity.max(),'null',g.bed_capacity.isna().sum())
print('audit flags',a.quality_flags.value_counts().to_dict())
print('excluded',a.loc[~a.included,['hospital_id','type','status','beds','decision']].to_dict('records'))
print('point range',g.total_bounds.tolist(),'id dup',g.hospital_id.duplicated().sum(),'geometry',g.geom_type.value_counts().to_dict(),'crs',g.crs)
print('files',[(p.name,p.stat().st_size) for p in [ws/'facilities.gpkg',ws/'audit.csv',ws/'analysis.py']])
