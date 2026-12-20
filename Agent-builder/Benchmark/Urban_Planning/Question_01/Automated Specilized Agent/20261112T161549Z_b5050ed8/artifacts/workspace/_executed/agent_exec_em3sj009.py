import os
from pathlib import Path
import geopandas as gpd, pandas as pd
D=Path(os.environ['AGENT_DATA_DIR'])
pop=gpd.read_file(D/'bronx_housing_population_allocated.gpkg')
nta=gpd.read_file(D/'nta_bronx.gpkg')[['nta2020','ntaname']]
g=pop.merge(nta,on='nta2020',validate='one_to_one')
print('sum population',g.estimated_residents.sum())
print('formula discrepancy max', (g.hypothetical_new_units - 12000*g.estimated_residents/g.estimated_residents.sum()).abs().max())
print('zero allocation neighborhoods')
print(g[g.hypothetical_new_units.eq(0)][['nta2020','ntaname','estimated_residents']].to_string(index=False))
print('\nHighest 5')
x=g.sort_values('hypothetical_new_units',ascending=False).head(5).copy(); x['share_pct']=100*x.hypothetical_new_units/12000; print(x[['nta2020','ntaname','estimated_residents','hypothetical_new_units','share_pct']].to_string(index=False))
print('\nLowest positive')
x=g[g.hypothetical_new_units.gt(0)].sort_values('hypothetical_new_units').head(4).copy();x['share_pct']=100*x.hypothetical_new_units/12000; print(x[['nta2020','ntaname','estimated_residents','hypothetical_new_units','share_pct']].to_string(index=False))