import geopandas as gpd, os, json, math
from pathlib import Path
p=Path(os.environ['AGENT_DATA_DIR'])/'counties.geojson'; g=gpd.read_file(p)
f=g[g.STATEFP.astype(str).str.zfill(2)=='12'].copy()
print('Florida rows',len(f),'unique GEOID',f.GEOID.nunique(),'names',f.NAME.nunique())
print(f[['GEOID','NAME','COUNTYFP','CENSUSAREA']].sort_values('NAME').to_string(index=False))
print('multiparts',f.loc[f.geom_type=='MultiPolygon',['GEOID','NAME']].to_dict('records'))
print('holes',sum(sum(len(poly.interiors) for poly in geom.geoms) if geom.geom_type=='MultiPolygon' else len(geom.interiors) for geom in f.geometry))
