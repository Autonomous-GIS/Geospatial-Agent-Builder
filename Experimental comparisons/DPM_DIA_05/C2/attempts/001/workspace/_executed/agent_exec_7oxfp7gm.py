import geopandas as gpd,pandas as pd, numpy as np, shapely, os, fiona
from pathlib import Path
W=Path(os.environ['AGENT_WORKSPACE']); D=Path(os.environ['AGENT_DATA_DIR'])
a=pd.read_csv(W/'audit.csv'); r=gpd.read_file(D/'roads_wa.gpkg',layer='roads'); k=r[r.county_geoid=='53033'].reset_index(drop=True)
print('audit',a.shape,'gpkg layers',fiona.listlayers(W/'roads_reviewed.gpkg'))
out=gpd.read_file(W/'roads_reviewed.gpkg',layer='roads_reviewed'); print('output',len(out),out.crs,'columns',out.columns.tolist())
print('audit checks',a.groupby('county_relation').size().to_dict(),'covered',a.county_inside_ft.sum(),'outside',a.county_outside_ft.sum())
print('IDs source repeated king rows',sum(a.linearid_n_source>1),'extra counties',a.loc[a.linearid_n_source>1,'linearid_counties_source'].value_counts().to_dict())
print('geom duplicate rows/groups',a.equal_geom_n.gt(1).sum(),a.loc[a.equal_geom_n.gt(1),'equal_geom_sha256'].nunique(),'excess',sum(a.equal_geom_n-1))
print('raw duplicates excess',sum(a.raw_wkb_n-1),'shared endpoint row count',sum(a.shared_endpoint_n>0),'shared endpoints incidences',a.shared_endpoint_n.sum(),'boundary endpoint count <1ft',a.endpoints_within_1ft_boundary.sum(),'<=10ft',a.endpoints_within_10ft_boundary.sum())
print('length ft quantiles',a.length_ft_2926.quantile([0,.25,.5,.75,.9,.95,.99,1]).round(1).to_dict(),'under 100ft',sum(a.length_ft_2926<100),'under 50',sum(a.length_ft_2926<50))
# Validate each output attr, geometry exact vs filtered source via geometry equals.
print('geom equality sample all exact',all(out.geometry.iloc[i].equals(k.geometry.iloc[i]) for i in [0,1,200,10000,66652]))
# For all cross-county repeated IDs check geometry equality and count
rep=a[a.linearid_n_source>1].LINEARID.tolist(); other=r[(r.LINEARID.isin(rep))&(r.county_geoid!='53033')]
byid={id:list(g) for id,g in r[r.LINEARID.isin(rep)].groupby('LINEARID').geometry}
print('cross rows',len(other),'IDs',other.LINEARID.nunique(),'all single same geom per ID',all(len(gs)==2 and gs[0].equals(gs[1]) for gs in byid.values()))
# exact-attribute duplicates geometry group counts differing attrs
cols=['FULLNAME','RTTYP','MTFCC','state_code','county_geoid']
groups=a[a.equal_geom_n>1].groupby('equal_geom_sha256')
same=0
for h,gp in groups:
 rows=k.loc[gp.index]
 if len({tuple(None if pd.isna(x) else x for x in row) for row in rows[cols].itertuples(index=False,name=None)})==1: same+=1
print('duplicate geom groups same nonid attrs',same)
