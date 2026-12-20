import os, geopandas as gpd, pandas as pd
D=os.environ['AGENT_DATA_DIR']; x=gpd.read_file(os.path.join(D,'park_property_area_nta.gpkg'))
for bor in ['Brooklyn','Queens']:
 g=x[x.boroname==bor].copy()
 print('\n',bor,'n',len(g),'geom CRS',g.crs,'valid',g.geometry.is_valid.sum(),'invalid',(~g.geometry.is_valid).sum())
 for c in ['park_property_m2','park_property_fraction','shape_area','total_population_estimate','age65_share_pct']:
  s=pd.to_numeric(g[c],errors='coerce'); print(c,'null',s.isna().sum(),'min',s.min(),'max',s.max(),'mean',s.mean())
 print(g.nsmallest(12,'park_property_fraction')[['nta2020','ntaname','park_property_m2','park_property_fraction','total_population_estimate']].to_string(index=False))
 print('highest',g.nlargest(5,'park_property_fraction')[['nta2020','ntaname','park_property_fraction']].to_string(index=False))
print('values borough',x.boroname.value_counts().to_dict(),'dupes NTA',x.nta2020.duplicated().sum())