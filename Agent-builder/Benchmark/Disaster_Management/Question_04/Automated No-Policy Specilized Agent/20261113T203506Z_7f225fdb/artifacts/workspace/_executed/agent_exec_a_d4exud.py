import geopandas as gpd, pandas as pd, os
b=os.environ['AGENT_DATA_DIR']
t=gpd.read_file(os.path.join(b,'lancaster_2020_population_tracts.gpkg'))
f=gpd.read_file(os.path.join(b,'ida_2021_lancaster_footprint.gpkg'))
print('tract population sum',t.P1_001N.sum(), 'n',len(t), 'zeros/na',t.P1_001N.isna().sum())
print('draft',pd.read_csv(os.path.join(b,'ida_population_exposure_draft.csv')).to_dict('records'))
print('footprint gridcodes',f.gridcode.value_counts(dropna=False).to_dict(),'feature count',len(f),'union area km2',f.to_crs(26918).geometry.union_all().area/1e6)
print('tract area sum km2',t.to_crs(26918).geometry.area.sum()/1e6)
print('valid',t.geometry.is_valid.all(),f.geometry.is_valid.all())
print('tract bounds',t.total_bounds,'f bounds',f.total_bounds)
