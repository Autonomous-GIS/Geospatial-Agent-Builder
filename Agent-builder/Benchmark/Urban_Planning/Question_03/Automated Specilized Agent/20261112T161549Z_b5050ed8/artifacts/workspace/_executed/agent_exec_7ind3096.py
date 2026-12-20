import os, geopandas as gpd, pandas as pd
b=os.environ['AGENT_DATA_DIR'];
p=gpd.read_file(os.path.join(b,'bronx_housing_population_allocated.gpkg')); e=gpd.read_file(os.path.join(b,'bronx_housing_equal_nta_allocated.gpkg')); n=gpd.read_file(os.path.join(b,'nta_bronx.gpkg'))
d=p.drop(columns='geometry').merge(e[['nta2020','hypothetical_new_units']].rename(columns={'hypothetical_new_units':'equal_units'}),on='nta2020').merge(n[['nta2020','ntaname']],on='nta2020')
d=d.rename(columns={'hypothetical_new_units':'pop_units'}); d['delta']=d.equal_units-d.pop_units
print('top older share')
print(d.dropna(subset=['older_adult_share_pct']).nlargest(8,'older_adult_share_pct')[['ntaname','estimated_residents','older_adult_share_pct','school_record_count','pop_units','equal_units','delta']].round(2).to_string(index=False))
print('specific allocations')
for name in ['Mott Haven-Port Morris','Concourse-Concourse Village','Melrose','Soundview-Bruckner-Bronx River','Bronx Park','Yankee Stadium-Macombs Dam Park']:
 print(d.loc[d.ntaname==name,['nta2020','ntaname','estimated_residents','older_adult_share_pct','school_record_count','pop_units','equal_units','delta']].round(2).to_dict('records'))
