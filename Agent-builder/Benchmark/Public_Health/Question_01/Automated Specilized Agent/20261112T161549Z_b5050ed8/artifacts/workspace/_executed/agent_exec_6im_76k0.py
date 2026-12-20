import pandas as pd, geopandas as gpd, os
from pathlib import Path
D=Path(os.environ['AGENT_DATA_DIR']); df=pd.read_csv(D/'places_nyc_tracts.csv'); g=gpd.read_file(D/'places_tracts_brooklyn.gpkg')
print('GPKG GEOID unique',g.GEOID.nunique(),'data brooklyn unique',df[df.countyname=='Kings'].tractfips.nunique())
print('gpkg-only',len(set(g.GEOID.astype(str))-set(df[df.countyname=='Kings'].tractfips.astype(str))),'data-only',len(set(df[df.countyname=='Kings'].tractfips.astype(str))-set(g.GEOID.astype(str))))
print('gpkg geoids sample',g.GEOID.astype(str).head(15).tolist())
print('g data one',g.loc[g.GEOID.astype(str).isin(df.tractfips.astype(str)),['GEOID','INTPTLAT','INTPTLON','countyname','casthma_crudeprev']].head(5).to_string(index=False))
print('tract code length distributions',df.tractfips.astype(str).str.len().value_counts().to_dict())
print('counts by county missing FIPS seq sample',df.groupby(['countyname']).tractfips.nunique().to_dict())
