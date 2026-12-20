import os, json, math
from pathlib import Path
import pandas as pd, geopandas as gpd
base=Path(os.environ['AGENT_DATA_DIR']); ws=Path(os.environ['AGENT_WORKSPACE'])
g=gpd.read_file(base/'tracts_az.gpkg',layer='tracts')
a=pd.read_csv(base/'acs_az.csv',dtype={'GEOID':'string','state':'string','county':'string','tract':'string'})
p=g[(g['STATEFP']=='04')&(g['COUNTYFP']=='021')].copy()
m=p.merge(a,on='GEOID',how='left',validate='one_to_one',indicator=True,suffixes=('_geo','_acs'))
inc=pd.to_numeric(m['median_household_income_usd_est'],errors='coerce')
pop=pd.to_numeric(m['total_population_est'],errors='coerce')
land=pd.to_numeric(m['ALAND'],errors='coerce')
print('eligible',int(inc.notna().sum()),'excluded',int(inc.isna().sum()),'tot pop',pop.sum(),'eligible pop',pop[inc.notna()].sum(),'excluded pop',pop[inc.isna()].sum())
print('land',land[inc.notna()].sum(),land[inc.isna()].sum(),land.sum(),'km2',land.sum()/1e6,'mi2',land.sum()/2589988.110336)
print('income range eligible',inc[inc.notna()].min(),inc[inc.notna()].max())
