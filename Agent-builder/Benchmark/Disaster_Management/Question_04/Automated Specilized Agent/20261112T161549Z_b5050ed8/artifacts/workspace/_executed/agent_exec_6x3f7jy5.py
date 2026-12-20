import os
from pathlib import Path
import geopandas as gpd, pandas as pd
from pyproj import Transformer
D=Path(os.environ['AGENT_DATA_DIR']); W=Path(os.environ['AGENT_WORKSPACE'])
ft=gpd.read_file(D/'ida_2021_lancaster_footprint.gpkg'); tr=gpd.read_file(D/'lancaster_2020_population_tracts.gpkg'); draft=pd.read_csv(D/'ida_population_exposure_draft.csv')
f=ft.to_crs(26918); t=tr.to_crs(26918)
# Independent checks from raw input and saved products
pop=pd.to_numeric(tr['P1_001N'],errors='raise'); total=int(pop.sum()); union=f.geometry.union_all(); tract_union=t.geometry.union_all()
intersection_area=union.intersection(tract_union).area
print('source CRS',ft.crs,tr.crs,'analysis bounds',t.total_bounds, 'footprint bounds',f.total_bounds)
print('draft csv',draft.to_dict(orient='records'))
print('population sum',total,'draft denominator',int(draft.study_area_total_residents.iloc[0]),'draft estimate',int(draft.estimated_exposed_residents.iloc[0]))
print('tracts total/unique/valid',len(tr),tr.GEOID.nunique(),tr.geometry.is_valid.all(),'county fips',tr.COUNTYFP.unique().tolist())
print('feature count/gridcodes/valid',len(ft),ft.gridcode.unique().tolist(),ft.geometry.is_valid.all())
print('footprint union vs feature sum sq m',union.area,f.geometry.area.sum(),'footprint outside tract area sq m',union.difference(tract_union).area)
print('tract union overlap vs tract sum sq m',tract_union.area,t.geometry.area.sum())
# spatial joins count and repeated counts
pairs=gpd.sjoin(t[['GEOID','P1_001N','geometry']],f[['Id','geometry']],how='inner',predicate='intersects')
print('intersect pairs',len(pairs),'unique tracts',pairs.GEOID.nunique(),'pair repeated pop sum',pd.to_numeric(pairs.P1_001N).sum())
# saved result sum and relation
alloc=pd.read_csv(W/'ida_tract_area_weighted_exposure.csv')
print('saved allocations sum',alloc.area_weighted_exposed_population.sum(),'rows',len(alloc),'population ceiling',alloc.population_2020_P1_001N.sum())
# transformer sanity compare hand transform of Lancaster point
trf=Transformer.from_crs(4326,26918,always_xy=True)
print('sanity point (-76.3,40.0) ->',trf.transform(-76.3,40.0))