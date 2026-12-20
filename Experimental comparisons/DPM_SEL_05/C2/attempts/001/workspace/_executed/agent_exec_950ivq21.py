import geopandas as gpd, pandas as pd, os
from pathlib import Path
ws=Path(os.environ['AGENT_WORKSPACE']); inp=Path(os.environ['AGENT_DATA_DIR'])
s=gpd.read_file(ws/'sites.gpkg')
c=gpd.read_file(inp/'counties.geojson')
c['GEOID']=c.GEOID.astype(str).str.zfill(5)
c=c[c.STATEFP.astype(str).str.zfill(2)=='42']
j=gpd.sjoin(s.to_crs(c.crs),c[['GEOID','geometry']],how='left',predicate='within')
counts=j.groupby('site_id').GEOID.agg(lambda x: sorted(set(x.dropna().astype(str))))
expected=s.set_index('site_id').spatial_geoid.astype(str)
print('independent within matches',len(counts), 'all unique single',all(len(v)==1 for v in counts), 'all same',all(counts.loc[k][0]==expected.loc[k] for k in counts.index), 'matched actual county flag',s.county_assignment_status.eq('MATCH').all())
print('build script lines',sum(1 for _ in open(ws/'analysis.py')),'deliverable sizes',{x:(ws/x).stat().st_size for x in ['sites.gpkg','observations.csv','decision_note.md','analysis.py']})