import geopandas as gpd, pandas as pd, os
from pathlib import Path
base=Path(os.environ['AGENT_DATA_DIR']); allr=gpd.read_file(base/'roads_pa.gpkg',layer='roads'); counties=gpd.read_file(base/'counties.geojson'); poly=counties.loc[counties.GEOID.eq('42027')].geometry.iloc[0]
r=allr.loc[allr.geometry.intersects(poly)].copy()
print('county attr',r.county_geoid.value_counts(dropna=False).to_dict(),'state',r.state_code.value_counts(dropna=False).to_dict())
print('null/blank LINEARID',r.LINEARID.isna().sum(),r.LINEARID.fillna('').str.strip().eq('').sum())
print('duplicate LINEARID groups/records',r.LINEARID.duplicated(keep=False).sum(),r.LINEARID.duplicated().sum())
r['wkb']=r.geometry.map(lambda x:x.wkb)
print('exact duplicate geometry records',r.wkb.duplicated(keep=False).sum(),'groups',r.loc[r.wkb.duplicated(keep=False),'wkb'].nunique())
print('exact geometry groups multiple IDs',r.groupby('wkb').LINEARID.nunique().gt(1).sum())
print('unique geometry',r.wkb.nunique())
# look for duplicate IDs all source and counts in Centre as cross-check, attribute variation as group
D=allr.loc[allr.LINEARID.duplicated(keep=False)].copy()
print('center duplicate IDs?', D.loc[D.geometry.intersects(poly),'LINEARID'].nunique())
print('same geometry+id duplicate rows',sum(g.geometry.iloc[0].equals(g.geometry.iloc[1]) for _,g in D.groupby('LINEARID')))
