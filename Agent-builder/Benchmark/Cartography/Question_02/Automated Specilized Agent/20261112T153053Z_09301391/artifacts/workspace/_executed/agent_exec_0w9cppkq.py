import os,geopandas as gpd,pandas as pd,numpy as np
x=gpd.read_file(os.path.join(os.environ['AGENT_DATA_DIR'],'park_property_area_nta.gpkg'))
for b in ['Brooklyn','Queens']:
 g=x[x.boroname==b].copy()
 for c in ['shape_area','park_property_m2','park_property_fraction']:
  g[c]=pd.to_numeric(g[c])
 g['ratio']=g.park_property_m2/g.shape_area
 print('\n',b)
 print(g[['ntaname','shape_area','park_property_m2','park_property_fraction','ratio']].head(5).to_string(index=False))
 print('ratio cov maxdiff', (g.ratio-g.park_property_fraction).abs().nlargest(5).values)
 print('shape area ratio to geod area?')
