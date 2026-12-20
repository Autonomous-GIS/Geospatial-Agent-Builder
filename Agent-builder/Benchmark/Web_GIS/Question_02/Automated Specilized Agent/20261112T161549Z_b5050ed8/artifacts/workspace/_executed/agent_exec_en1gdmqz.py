import geopandas as gpd, os
from pathlib import Path
base=Path(os.environ['AGENT_DATA_DIR']); p=gpd.read_file(base/'park_property_footprints_nyc.gpkg'); p=p[p.borough=='B']; n=gpd.read_file(base/'nta_brooklyn.gpkg')
idx=gpd.sjoin(p[['geometry']],n[['nta2020','ntaname','geometry']],predicate='intersects',how='left')
print('intersections unmatched',idx.ntaname.isna().sum(),'assignment count sum',idx.ntaname.notna().sum(),'features multi NTA',idx.groupby(level=0).size().gt(1).sum(),'max',idx.groupby(level=0).size().max())
miss=p.loc[~p.index.isin(idx.dropna(subset=['ntaname']).index)]
print('representative unmatched ids',miss[['name311','location','acres']].head(15).to_dict('records'))
