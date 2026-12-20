import geopandas as gpd, numpy as np, os, pandas as pd
from pathlib import Path
D=Path(os.environ['AGENT_DATA_DIR'])
s=gpd.read_file(D/'nta_population_brooklyn.gpkg')
a=gpd.read_file(D/'neighborhood_map_a.gpkg')
b=gpd.read_file(D/'neighborhood_map_b.gpkg')
# Join data by identifier and test attributes
j=s.merge(a.drop(columns='geometry').rename(columns={'older_resident_share':'map_a'}),on='nta2020',how='outer',indicator='a_join')
j=j.merge(b.drop(columns='geometry').rename(columns={'older_resident_share':'map_b'}),on='nta2020',how='outer',indicator='b_join')
j['recalc_pct']=100*j.age65_count_estimate/j.total_population_estimate
print('key/join',len(j),j.a_join.value_counts().to_dict(),j.b_join.value_counts().to_dict())
print('geometry equality',a.geometry.equals(b.geometry), 'CRS',a.crs,b.crs)
print('A vs source calc max abs',np.nanmax(np.abs(j.map_a-j.recalc_pct)))
print('B vs age65 max abs',np.nanmax(np.abs(j.map_b-j.age65_count_estimate)))
print('B vs population max abs',np.nanmax(np.abs(j.map_b-j.total_population_estimate)))
print('missing rows',j.loc[j.recalc_pct.isna(),['nta2020','ntaname','total_population_estimate','age65_count_estimate','map_a','map_b']].to_string(index=False))
print('top share');print(j.sort_values('recalc_pct',ascending=False)[['nta2020','ntaname','total_population_estimate','age65_count_estimate','recalc_pct']].head(12).to_string(index=False))
print('top count');print(j.sort_values('age65_count_estimate',ascending=False)[['nta2020','ntaname','total_population_estimate','age65_count_estimate','recalc_pct']].head(12).to_string(index=False))
print('totals population, 65+; valid and rows',j.total_population_estimate.sum(),j.age65_count_estimate.sum(),j.recalc_pct.notna().sum(),len(j))
print('NTAs null percent count',j.age65_share_pct.isna().sum(),'max discrepancy pct stored',np.nanmax(abs(j.age65_share_pct-j.recalc_pct)))
# inspect geography support categories
print(j.geography_support.value_counts(dropna=False).to_dict())