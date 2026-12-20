import os, geopandas as gpd,pandas as pd,numpy as np
from pathlib import Path
p=Path(os.environ['AGENT_DATA_DIR']);r=gpd.read_file(p/'roads_wa.gpkg');r['km']=r.to_crs(5070).geometry.length/1000;r['wkb']=r.geometry.to_wkb()
sum0=r.groupby('county_geoid').km.sum(); uniq=r.drop_duplicates(['county_geoid','wkb']).groupby('county_geoid').km.sum()
print('raw/unique',sum0.sum(),uniq.sum(),'dup excess km',sum0.sum()-uniq.sum(),'pct',100*(sum0.sum()-uniq.sum())/sum0.sum())
wa=gpd.read_file(p/'counties.geojson');wa=wa[wa.STATEFP=='53'].copy();wa.GEOID=wa.GEOID.astype(str).str.zfill(5)
pop=pd.read_csv(p/'county_population.csv',dtype={'GEOID':str});pop.GEOID=pop.GEOID.str.zfill(5)
d=wa[['GEOID','NAME']].merge(sum0.rename('raw'),left_on='GEOID',right_index=True).merge(uniq.rename('unique'),left_on='GEOID',right_index=True).merge(pop[['GEOID','population_2024']],on='GEOID')
d['rawrank']=d.raw.rank(method='min').astype(int);d['uniquerank']=d.unique.rank(method='min').astype(int);d['pc']=d.unique/d.population_2024*1000;d['pcrank']=d.pc.rank(method='min').astype(int);d['diff_pct']=100*(d.raw-d.unique)/d.raw
print('largest pct',d.nlargest(8,'diff_pct')[['NAME','raw','unique','diff_pct','rawrank','uniquerank','pcrank','pc']].round(2).to_string(index=False))
print('rank difference raw to unique',d.assign(delta=d.uniquerank-d.rawrank).sort_values('delta')[['NAME','rawrank','uniquerank','delta']].to_string(index=False))
print('raw vs unique pc lowest',d.nsmallest(10,'pc')[['NAME','pc','pcrank','rawrank','uniquerank','diff_pct']].round(2).to_string(index=False))
