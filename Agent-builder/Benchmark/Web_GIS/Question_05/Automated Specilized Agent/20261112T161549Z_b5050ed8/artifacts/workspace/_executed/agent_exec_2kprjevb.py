import geopandas as gpd, pathlib, os, fiona, json, pandas as pd
D=pathlib.Path(os.environ['AGENT_DATA_DIR'])
p=gpd.read_file(D/'park_property_footprints_nyc.gpkg'); n=gpd.read_file(D/'nta_brooklyn.gpkg'); s=gpd.read_file(D/'schools_brooklyn.gpkg')
print('parks validity',p.geometry.is_valid.sum(), 'empty',p.geometry.is_empty.sum(), 'ids unique',p[':id'].nunique(), 'objectid unique',p.objectid.nunique())
print('schools geom valid',s.geometry.is_valid.sum(),'ATS unique',s.ATS.nunique(),'coords equal', ((s.geometry.x-s.Longitude.astype(float)).abs()<1e-8).all() and ((s.geometry.y-s.Latitude.astype(float)).abs()<1e-8).all())
print('nta valid',n.geometry.is_valid.sum(),'ids unique',n.nta2020.nunique())
print('park borough',p.borough.value_counts(dropna=False).to_dict())
print('park categ',p.typecategory.value_counts(dropna=False).head(30).to_dict())
# spatial joins indexed
j=gpd.sjoin(p[[':id','geometry']], n[['nta2020','ntaname','geometry']], how='inner', predicate='intersects')
js=gpd.sjoin(s[['ATS','geometry']], n[['nta2020','ntaname','geometry']], how='left', predicate='within')
print('parks distinct intersect BK',j[':id'].nunique(),'join pairs',len(j),'unassigned schools',js.nta2020.isna().sum(),'school assigned',js.ATS.nunique())
print('park ids per neighborhood summary',j.groupby('ntaname')[':id'].nunique().describe().to_dict())
print('school per neighborhood summary',js.groupby('ntaname').ATS.nunique().describe().to_dict())
print('park missing name/address',p.signname.isna().sum(),p.address.isna().sum(),'record semantic',p.park_data_semantics.value_counts().to_dict())
# precision and geojson sizes
for g in [p,s,n]:
 print(g.estimate_utm_crs() if False else '')
