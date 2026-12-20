import os,json
from pathlib import Path
import geopandas as gpd, pandas as pd
from shapely.validation import explain_validity
D=Path(os.environ['AGENT_DATA_DIR']); W=Path(os.environ['AGENT_WORKSPACE'])
foot=gpd.read_file(D/'ida_2021_lancaster_footprint.gpkg'); tr=gpd.read_file(D/'lancaster_2020_population_tracts.gpkg')
print('tract totals numeric',pd.to_numeric(tr.P1_001N,errors='coerce').sum(),'valid n',pd.to_numeric(tr.P1_001N,errors='coerce').notna().sum())
print('unique tract IDs',tr.GEOID.nunique(),'dups',tr.GEOID.duplicated().sum())
print('gridcode counts',foot.gridcode.value_counts().to_dict(),'id range',foot.Id.min(),foot.Id.max())
print('foot bounds',foot.total_bounds,'tract bounds',tr.total_bounds)
print('valid footprints',foot.geometry.is_valid.sum(), 'valid tracts',tr.geometry.is_valid.sum())
print('area geographic foot',foot.geometry.area.sum(),'tract',tr.geometry.area.sum())
print('foot union pieces',len(foot.geometry.unary_union.geoms) if foot.geometry.unary_union.geom_type=='MultiPolygon' else 1,'union type',foot.geometry.unary_union.geom_type)
print('coverage/counts county',tr.COUNTYFP.value_counts().to_dict(),'state',tr.STATEFP.value_counts().to_dict())
try:
 print('project crs test',tr.to_crs('EPSG:26918').geometry.area.sum())
except Exception as e: print('proj error',repr(e))
# likely overlaps via geopandas sjoin
print('sum population',tr.P1_001N.astype(int).sum())
