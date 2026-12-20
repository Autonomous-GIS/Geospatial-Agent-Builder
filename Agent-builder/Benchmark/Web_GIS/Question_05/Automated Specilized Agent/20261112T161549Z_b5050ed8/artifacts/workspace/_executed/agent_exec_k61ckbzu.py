import geopandas as gpd,os,pathlib,fiona
D=pathlib.Path(os.environ['AGENT_DATA_DIR'])
for fn in ['park_property_footprints_nyc.gpkg','nta_brooklyn.gpkg','schools_brooklyn.gpkg']:
 g=gpd.read_file(D/fn); print(fn,'fields',[c for c in g.columns if 'date' in c.lower() or 'time' in c.lower() or 'updated' in c.lower() or 'created' in c.lower()])
 for c in [c for c in g.columns if c.lower() in [':created_at',':updated_at','created_at','updated_at','acquisitiondate']]:
  x=g[c].dropna();print(c,x.min(),x.max(),x.nunique())
