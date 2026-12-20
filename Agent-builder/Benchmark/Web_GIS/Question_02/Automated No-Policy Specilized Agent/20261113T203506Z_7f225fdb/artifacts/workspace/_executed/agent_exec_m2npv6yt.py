import geopandas as gpd,os
from pathlib import Path
base=Path(os.environ['AGENT_DATA_DIR']);p=gpd.read_file(base/'park_property_footprints_nyc.gpkg'); n=gpd.read_file(base/'nta_brooklyn.gpkg'); pb=p[p.borough.astype(str).str.upper().eq('B')].copy()
a=gpd.GeoDataFrame({'park_row':pb.index},geometry=pb.geometry.representative_point(),crs=pb.crs)
j=gpd.sjoin(a,n[['nta2020','ntaname','geometry']],how='left',predicate='within')
print('p len',len(pb),'join len',len(j),'matched rows',j.nta2020.notna().sum(),'unique assigned parks',j.dropna(subset=['nta2020']).park_row.nunique(),'nta counts',j.nta2020.value_counts(dropna=False).head().to_dict())
print('unique source id',pb.index.nunique(),'keys',j.park_row.nunique(),'sample',j.head().to_string())