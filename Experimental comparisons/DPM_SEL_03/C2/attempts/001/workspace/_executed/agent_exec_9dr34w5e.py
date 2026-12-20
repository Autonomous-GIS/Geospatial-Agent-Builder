import geopandas as gpd, pandas as pd, os, numpy as np
from pathlib import Path
root=Path(os.environ['AGENT_DATA_DIR']); ws=Path(os.environ['AGENT_WORKSPACE'])
r=gpd.read_file(root/'roads_pa.gpkg',layer='roads'); c=gpd.read_file(root/'counties.geojson'); poly=c.loc[c.GEOID=='42027'].geometry.iloc[0]
idx=r.sindex.query(poly,predicate='intersects')
direct=[i for i,g in r.geometry.iloc[idx].items() if g.intersects(poly)]
print('index vs direct candidate match',len(idx),len(direct),set(idx)==set(direct))
out=pd.read_csv(ws/'results.csv')
print('CSV rows',len(out),'dupe source rows',out.source_row.duplicated().sum(),'dupe ids',out.LINEARID.duplicated().sum())
print(out.groupby('comparison').agg(n=('source_row','size'), clipped_km=('county_clipped_length_m',lambda s:s.sum()/1000), full_km=('full_feature_length_m',lambda s:s.sum()/1000)).to_dict('index'))
print('mapped zero clipped',len(out[(out.mapped_intersects_county)&(~out.positive_county_length)]))
print('code only any nonzero clipped',int((out.loc[out.comparison=='recorded_code_only','county_clipped_length_m']>0).sum()))
print('geometries input validity/CRS',r.crs,int((~r.geometry.is_valid).sum()),int(r.geometry.isna().sum()),r.geometry.geom_type.unique().tolist())