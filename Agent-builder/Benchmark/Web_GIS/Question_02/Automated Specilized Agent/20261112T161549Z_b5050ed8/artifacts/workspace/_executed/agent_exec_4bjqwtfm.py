import geopandas as gpd, pandas as pd, os
from pathlib import Path
base=Path(os.environ['AGENT_DATA_DIR'])
p=gpd.read_file(base/'park_property_footprints_nyc.gpkg')
n=gpd.read_file(base/'nta_brooklyn.gpkg')
s=gpd.read_file(base/'schools_brooklyn.gpkg')
print('park borough vals',p.borough.value_counts(dropna=False).to_dict())
pb=p[p.borough=='B'].copy()
print('Brooklyn park rows',len(pb),'retired',pb.retired.value_counts(dropna=False).to_dict(),'name blanks',pb.name311.isna().sum(),'acres nonnumeric',pd.to_numeric(pb.acres,errors='coerce').isna().sum())
print('classes',pb['class'].value_counts(dropna=False).head(12).to_dict())
print('typecategories',pb.typecategory.value_counts(dropna=False).head(15).to_dict())
print('Schools rows',len(s),'unique ATS',s.ATS.nunique(),'null',s.Name.isna().sum(),'dup coords',s.geometry.duplicated().sum())
print('NTA',len(n), 'names unique',n.ntaname.nunique())
# Assign park feature using point_on_surface, school's point; in polygon via sjoin
from shapely.geometry import Point
pb['representative']=pb.geometry.representative_point()
for label,g,geomcol in [('parks',pb,'representative'),('schools',s,'geometry')]:
 idx=gpd.sjoin(g.set_geometry(geomcol),n[['nta2020','ntaname','geometry']],how='left',predicate='within')
 print(label,'unassigned',idx.ntaname.isna().sum(),'duplicated assignments',idx.index.duplicated().sum())
 print(idx.ntaname.value_counts().head())
