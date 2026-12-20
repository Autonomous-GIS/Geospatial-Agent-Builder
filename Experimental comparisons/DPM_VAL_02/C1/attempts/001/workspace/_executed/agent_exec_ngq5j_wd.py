import os, geopandas as gpd, pandas as pd
W=os.environ['AGENT_WORKSPACE']; a=pd.read_csv(os.path.join(W,'tx_hospital_county_audit.csv'),dtype={'recorded_county_fips':str,'mapped_county_fips':str}); e=gpd.read_file(os.path.join(W,'tx_hospital_exceptions.gpkg'),layer='hospital_exceptions')
print('audit',a.shape,'unique ids',a.hospital_id.nunique(),'statuses',a.audit_status.value_counts().to_dict())
print('exceptions',e.shape,'unique ids',e.hospital_id.nunique(),'crs',e.crs,'geometry',e.geom_type.value_counts().to_dict(),'empty',e.geometry.is_empty.sum())
print('fields',list(e.columns))
print('audit exceptions equal',set(a.loc[a.audit_status.ne('MATCH'),'hospital_id'])==set(e.hospital_id))
print('files',[(f,os.path.getsize(os.path.join(W,f))) for f in ['tx_hospital_county_audit.csv','tx_hospital_exceptions.gpkg','review_notes.md']])