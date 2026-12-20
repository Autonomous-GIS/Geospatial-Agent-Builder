import pandas as pd, os, numpy as np
from pathlib import Path
out=Path(os.environ['AGENT_WORKSPACE']); csv=out/'road_boundary_audit.csv'
d=pd.read_csv(csv,dtype={'county_geoid':'string','dominant_mapped_geoid':'string','mapped_county_geoids':'string'})
cov=d.county_coverage_length_pct.fillna(0); rec=d.recorded_county_length_pct.fillna(0)
valid=d.recorded_county_name.notna()
status=np.full(len(d),'NO_INTERSECTION',dtype=object)
status[(cov>0)&(cov<50)]='LOW_COVERAGE_REVIEW'
status[(cov>=50)&(rec>=99)]='STRONG_MATCH'
status[(cov>=50)&(rec>=50)&(rec<99)]='PARTIAL_MATCH'
status[(cov>=50)&(rec<50)]='ASSOCIATION_MISMATCH'
status[~valid.to_numpy()]='INVALID_RECORDED_GEOID'
d['audit_status']=status
d.to_csv(csv,index=False)
# metrics
counts=pd.Series(status).value_counts().to_dict()
king=d.county_geoid.eq('53033')
kcounts=d.loc[king,'audit_status'].value_counts().to_dict()
comparable=d.audit_status.isin(['STRONG_MATCH','PARTIAL_MATCH','ASSOCIATION_MISMATCH'])
kcomp=king & comparable
state_agree=(d.audit_status.isin(['STRONG_MATCH','PARTIAL_MATCH']).sum())/comparable.sum()*100
king_agree=(d.loc[king,'audit_status'].isin(['STRONG_MATCH','PARTIAL_MATCH']).sum())/kcomp.sum()*100
# read source-side unique/geometry facts for audit trail
import geopandas as gpd
base=Path(os.environ['AGENT_DATA_DIR']); g=gpd.read_file(base/'roads_wa.gpkg',layer='roads')
# How many non-King county associations have positive length in King, derived from pipe-delimited field
in_king=d.mapped_county_geoids.fillna('').str.split('|').apply(lambda xs:'53033' in xs)
other_king=int((in_king & ~king).sum())
print('overall',counts,'King',kcounts,'comparables',int(comparable.sum()),'agree%',round(state_agree,4),'King comparable',int(kcomp.sum()),'King agree%',round(king_agree,4),'other assoc overlapping King',other_king)
print('source records',len(g),'duplicate LINEARID extras',int(g.LINEARID.duplicated().sum()),'invalid geoms',int((~g.geometry.is_valid).sum()),'CRS',g.crs)
