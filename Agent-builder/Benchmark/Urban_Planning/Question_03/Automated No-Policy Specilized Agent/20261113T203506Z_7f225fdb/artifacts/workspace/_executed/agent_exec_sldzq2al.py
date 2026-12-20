import geopandas as gpd, os, pandas as pd
D=os.environ['AGENT_DATA_DIR']; n=gpd.read_file(D+'/nta_bronx.gpkg')
print(n.groupby(['boroname','borocode']).size().to_string())
print(n.loc[~n.boroname.astype(str).str.contains('Bronx',case=False),['nta2020','ntaname','boroname','borocode','ntatype']].to_string(index=False))
print(n.ntatype.value_counts().to_string())
# population / older stats among populated and type
p=gpd.read_file(D+'/bronx_housing_population_allocated.gpkg')
print('na age',p.older_adult_share_pct.isna().sum(),'age zero',p.older_adult_share_pct.eq(0).sum(),'age non-null count',p.older_adult_share_pct.notna().sum())
print('population >0',sum(p.estimated_residents>0),'older share pop-weighted', (p.estimated_residents*p.older_adult_share_pct.fillna(0)).sum()/p.estimated_residents.sum())
