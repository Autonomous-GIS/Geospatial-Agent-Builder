# Re-open deliverable and inspect key aggregate stats; reconstruct arrays from saved fields.
import pandas as pd, geopandas as gpd, os
p=os.path.join(os.environ['AGENT_WORKSPACE'],'road_boundary_audit.csv')
d=pd.read_csv(p,dtype={'county_geoid':'string','dominant_mapped_geoid':'string','LINEARID':'string'})
king=d.county_geoid.eq('53033')
print('king status',d.loc[king,'audit_status'].value_counts().to_dict())
print('king recorded pct by status',d.loc[king].groupby('audit_status').recorded_county_length_pct.agg(['count','mean','min','median']).round(3).to_dict('index'))
print('king mismatch dominant',d.loc[king & d.audit_status.eq('ASSOCIATION_MISMATCH'),'dominant_mapped_county'].value_counts().head(10).to_dict())
print('King no intersection',d.loc[king & d.audit_status.eq('NO_INTERSECTION'),['LINEARID','FULLNAME','county_geoid','line_length_m']].head(5).to_dict('records'))
print('records intersecting King but recorded elsewhere',d.loc[~king & d.mapped_county_geoids.astype(str).str.contains(r'(^|\\|)53033($|\\|)',regex=True)].shape[0])
print('all mismatch dominants',d.loc[d.audit_status.eq('ASSOCIATION_MISMATCH'),'dominant_mapped_county'].value_counts().head(10).to_dict())
print('duplicate IDs',d.LINEARID.duplicated().sum(),'empty mapped',d.mapped_county_geoids.eq('').sum())
print('mapped counties >1',d.mapped_county_geoids.str.contains(r'\\|').sum())