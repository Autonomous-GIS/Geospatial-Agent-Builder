import os, geopandas as gpd,pandas as pd
from pathlib import Path
r=gpd.read_file(Path(os.environ['AGENT_DATA_DIR'])/'roads_wa.gpkg')
r['wkb']=r.geometry.to_wkb()
dup=r[r.wkb.duplicated(keep=False)]
print('dup geom rows',len(dup),'groups',dup.wkb.nunique())
print('same county duplication cases',sum((g.county_geoid.nunique()==1) for _,g in dup.groupby('wkb')),'multi county',sum((g.county_geoid.nunique()>1) for _,g in dup.groupby('wkb')))
print('all dup linear ids same as repeated geometry?',dup.LINEARID.nunique(), 'linearid count',r[r.LINEARID.duplicated(False)].LINEARID.nunique())
print('max road duplication length among repeated geom projected (one copy)', dup.drop_duplicates('wkb').to_crs(5070).geometry.length.sum()/1000)
