import geopandas as gpd, os
from pathlib import Path
base=Path(os.environ['AGENT_DATA_DIR'])
p=gpd.read_file(base/'park_property_footprints_nyc.gpkg')
print('borough',p.borough.value_counts(dropna=False).to_dict())
b=p[p.borough.str.upper().isin(['B','BK','BROOKLYN'])]
print('brooklyn',len(b),'bounds',b.total_bounds,'named',b.name311.notna().sum())
print('class',b.typecategory.value_counts(dropna=False).head(20).to_dict())
s=gpd.read_file(base/'schools_brooklyn.gpkg'); print('schools',len(s),'bbox',s.total_bounds,'missing name',s.Name.isna().sum())
n=gpd.read_file(base/'nta_brooklyn.gpkg'); print('nta',len(n),'bounds',n.total_bounds,'borough names',n.boroname.unique())
print('park acres stats',b.acres.astype(float).describe().to_dict())
print('file sizes original')