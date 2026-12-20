import geopandas as gpd, os
base=os.environ['AGENT_DATA_DIR']
parks=gpd.read_file(os.path.join(base,'park_property_footprints_nyc.gpkg'))
nta=gpd.read_file(os.path.join(base,'nta_brooklyn.gpkg'))
sch=gpd.read_file(os.path.join(base,'schools_brooklyn.gpkg'))
pb=parks[parks.borough.eq('B')].copy()
print('parks B',len(pb),'ntas',len(nta),'schools',len(sch))
# use representative interior point to assign polygons
pb['anchor']=pb.geometry.representative_point()
joined=gpd.sjoin(gpd.GeoDataFrame(pb.drop(columns='geometry'),geometry=pb.anchor,crs=pb.crs),nta[['nta2020','ntaname','geometry']],how='left',predicate='within')
print('assigned',joined.nta2020.notna().sum(),'unassigned',joined.nta2020.isna().sum(),'duplicates',joined.index.duplicated().sum())
sj=gpd.sjoin(sch,nta[['nta2020','ntaname','geometry']],how='left',predicate='within')
print('schools assigned',sj.nta2020.notna().sum(),'unassigned',sj.nta2020.isna().sum())
print('B parks categories',pb.subcategory.value_counts().head().to_dict())
print('size geojson:')
