import os, fiona, pandas as pd, geopandas as gpd
from pathlib import Path
p=Path(os.environ['AGENT_DATA_DIR'])
g=gpd.read_file(p/'counties.geojson')
print('geo rows',len(g),'states',g.STATEFP.value_counts().to_dict(),'WA',g[g.STATEFP=='53'].NAME.tolist())
pop=pd.read_csv(p/'county_population.csv'); print('pop',pop.shape,pop.columns.tolist()); print(pop.head(5).to_dict('records')); print('pop years',[(c,pop[c].nunique()) for c in pop.columns if 'year' in c.lower()])
print('layers',fiona.listlayers(p/'roads_wa.gpkg'))
for ly in fiona.listlayers(p/'roads_wa.gpkg'):
 with fiona.open(p/'roads_wa.gpkg',layer=ly) as s: print(ly,'n',len(s),'crs',s.crs,'schema',s.schema)
